from typing import Any, Optional, List, Dict
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request, Form, status, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.web.dependencies import require_web_user
from app.models.provider import Driver
from app.models.vehicle import Vehicle
from app.models.dispatch import VehicleAssignment, Trip
from app.models.emergency import EmergencyRequest
from app.models.user import User
from app.services.vehicle.vehicle_service import vehicle_service
from app.services.emergency.emergency_service import emergency_service
from app.repositories.emergency_repository import emergency_repository
from app.websocket.connection_manager import ws_manager
from app.core.logging import logger
from app.utils.geo import haversine_distance_km, estimate_travel_time_minutes

templates = Jinja2Templates(directory="templates")
router = APIRouter()


NO_CACHE_HEADERS = {
    "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
    "Pragma": "no-cache",
    "Expires": "0",
}


def _cancel_other_pending_assignments(
    db: Session,
    emergency_id: int,
    keep_assignment_id: int,
    keep_vehicle_id: Optional[int] = None,
) -> None:
    """Close any stale PENDING assignments for an emergency once accepted, releasing unused vehicles."""
    other_pending = db.query(VehicleAssignment).filter(
        VehicleAssignment.emergency_id == emergency_id,
        VehicleAssignment.id != keep_assignment_id,
        VehicleAssignment.status == "PENDING"
    ).all()
    for oa in other_pending:
        oa.status = "CANCELLED"
        if oa.trip and oa.trip.status not in ["COMPLETED", "CANCELLED"]:
            oa.trip.status = "CANCELLED"
        if oa.vehicle and oa.vehicle.id != keep_vehicle_id:
            still_in_use = db.query(VehicleAssignment).filter(
                VehicleAssignment.vehicle_id == oa.vehicle.id,
                VehicleAssignment.id != oa.id,
                VehicleAssignment.status == "ACCEPTED"
            ).first()
            if not still_in_use:
                oa.vehicle.availability_status = "AVAILABLE"


def _resolve_driver_active_assignment(db: Session, driver: Driver) -> Optional[VehicleAssignment]:
    """
    Resolve the single active assignment (ACCEPTED first, then valid PENDING) for this driver.
    Cleans up stale/ended/duplicate rows and never steals calls belonging to other drivers.
    """
    ended_emg_statuses = {"COMPLETED", "CANCELLED"}
    pre_accept_emg_statuses = {"VEHICLE_ASSIGNED", "SUBMITTED", "UNDER_REVIEW"}
    post_accept_emg_statuses = {
        "DRIVER_ACCEPTED", "EN_ROUTE_TO_PICKUP", "ARRIVED_AT_PICKUP",
        "PATIENT_ONBOARD", "EN_ROUTE_TO_DESTINATION"
    }

    driver_vehicle_ids = [
        v.id for v in db.query(Vehicle).filter(Vehicle.current_driver_id == driver.id).all()
    ]

    # Candidate assignments explicitly belonging to this driver (or unowned on driver's vehicle)
    q = db.query(VehicleAssignment).filter(VehicleAssignment.status.in_(["PENDING", "ACCEPTED"]))
    if driver_vehicle_ids:
        q = q.filter(
            (VehicleAssignment.driver_id == driver.id) |
            ((VehicleAssignment.driver_id.is_(None)) & (VehicleAssignment.vehicle_id.in_(driver_vehicle_ids)))
        )
    else:
        q = q.filter(VehicleAssignment.driver_id == driver.id)

    candidates = q.order_by(VehicleAssignment.id.desc()).all()
    changed = False
    accepted_candidate = None
    pending_candidates: List[VehicleAssignment] = []

    for cand in candidates:
        emg = cand.emergency
        trip = cand.trip
        if not emg or emg.current_status in ended_emg_statuses:
            cand.status = "COMPLETED" if (emg and emg.current_status == "COMPLETED") else "CANCELLED"
            if trip and trip.status not in ["COMPLETED", "CANCELLED"]:
                trip.status = cand.status
            changed = True
            continue
        if emg.current_status == "SEARCHING_VEHICLES":
            cand.status = "CANCELLED"
            if trip and trip.status not in ["COMPLETED", "CANCELLED"]:
                trip.status = "CANCELLED"
            changed = True
            continue
        if cand.status == "ACCEPTED" and trip and trip.status in ["COMPLETED", "CANCELLED"]:
            cand.status = trip.status
            changed = True
            continue

        if cand.status == "ACCEPTED":
            if accepted_candidate is None:
                accepted_candidate = cand
            continue

        # Stale PENDING assignment when emergency was already accepted by someone else or this driver rejected earlier
        if cand.status == "PENDING":
            already_accepted = db.query(VehicleAssignment).filter(
                VehicleAssignment.emergency_id == cand.emergency_id,
                VehicleAssignment.status == "ACCEPTED"
            ).first()
            declined_earlier = db.query(VehicleAssignment).filter(
                VehicleAssignment.emergency_id == cand.emergency_id,
                VehicleAssignment.driver_id == driver.id,
                VehicleAssignment.status.in_(["REJECTED", "CANCELLED"])
            ).first()
            if already_accepted or declined_earlier or emg.current_status in post_accept_emg_statuses or emg.current_status not in pre_accept_emg_statuses:
                cand.status = "CANCELLED"
                if trip and trip.status not in ["COMPLETED", "CANCELLED"]:
                    trip.status = "CANCELLED"
                changed = True
                continue
            pending_candidates.append(cand)

    if accepted_candidate:
        # Ensure stale PENDING rows on this emergency or driver don't linger
        for pc in pending_candidates:
            if pc.emergency_id == accepted_candidate.emergency_id:
                pc.status = "CANCELLED"
                changed = True
        if changed:
            db.commit()
        return accepted_candidate

    if changed:
        db.commit()

    if driver.is_on_duty and pending_candidates:
        chosen = pending_candidates[0]
        if chosen.driver_id is None:
            chosen.driver_id = driver.id
            db.commit()
        return chosen

    return None


@router.get("/driver/hud")
@router.get("/driver/console")
@router.get("/driver/trips")
def driver_alias_redirect():
    return RedirectResponse("/driver/dashboard", status_code=status.HTTP_302_FOUND)


@router.get("/driver/dashboard", response_class=HTMLResponse)
def driver_dashboard(
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
    if not driver:
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)

    active_assignment = _resolve_driver_active_assignment(db, driver)
    has_active_mission = bool(active_assignment and active_assignment.status == "ACCEPTED")

    # Uber / Ola style: Nearby Open Emergency Requests Pool (shown when driver does not have an active mission)
    nearby_requests = []
    if driver.is_on_duty and not has_active_mission:
        driver_lat = 17.4239
        driver_lng = 78.4519
        driver_veh = db.query(Vehicle).filter(Vehicle.current_driver_id == driver.id).first()
        if driver_veh and driver_veh.latest_location:
            driver_lat = driver_veh.latest_location.latitude
            driver_lng = driver_veh.latest_location.longitude

        declined_emg_ids = {
            row[0] for row in db.query(VehicleAssignment.emergency_id).filter(
                VehicleAssignment.driver_id == driver.id,
                VehicleAssignment.status.in_(["REJECTED", "CANCELLED"])
            ).all()
        }

        open_emgs = db.query(EmergencyRequest).filter(
            EmergencyRequest.current_status.in_(["SUBMITTED", "SEARCHING_VEHICLES", "UNDER_REVIEW"])
        ).order_by(EmergencyRequest.requested_at.desc()).all()

        pending_emgs = db.query(EmergencyRequest).join(
            VehicleAssignment, VehicleAssignment.emergency_id == EmergencyRequest.id
        ).filter(
            VehicleAssignment.status == "PENDING",
            EmergencyRequest.current_status.in_(["VEHICLE_ASSIGNED", "SEARCHING_VEHICLES", "SUBMITTED"])
        ).all()

        accepted_emg_ids = {
            row[0] for row in db.query(VehicleAssignment.emergency_id).filter(
                VehicleAssignment.status == "ACCEPTED"
            ).all()
        }

        candidates_map = {}
        for e in open_emgs + pending_emgs:
            if e.id in accepted_emg_ids:
                continue
            if active_assignment and active_assignment.emergency_id == e.id and active_assignment.status == "ACCEPTED":
                continue
            if e.id not in candidates_map:
                candidates_map[e.id] = e

        now_utc = datetime.now(timezone.utc)
        for e in candidates_map.values():
            try:
                dist = haversine_distance_km(driver_lat, driver_lng, e.pickup_latitude, e.pickup_longitude)
            except Exception:
                dist = 2.5
            eta = estimate_travel_time_minutes(dist)

            diff_sec = 0
            if e.requested_at:
                req_dt = e.requested_at if e.requested_at.tzinfo else e.requested_at.replace(tzinfo=timezone.utc)
                diff_sec = max(int((now_utc - req_dt).total_seconds()), 0)
            if diff_sec < 60:
                time_ago = f"{diff_sec}s ago"
            elif diff_sec < 3600:
                time_ago = f"{diff_sec // 60}m ago"
            else:
                time_ago = f"{diff_sec // 3600}h ago"

            nearby_requests.append({
                "emergency": e,
                "distance_km": dist,
                "eta_minutes": eta,
                "is_critical": bool(e.priority and e.priority.code == "CRITICAL"),
                "time_ago": time_ago,
                "has_driver_cancelled": bool(e.cancellation_reason and "Driver" in e.cancellation_reason),
                "declined_by_me": bool(e.id in declined_emg_ids),
            })

        nearby_requests.sort(key=lambda x: (x["declined_by_me"], not x["is_critical"], x["distance_km"]))

    # Ensure accepted assignment has an active Trip record created
    trip = None
    if active_assignment and active_assignment.status == "ACCEPTED":
        trip = active_assignment.trip
        if not trip:
            trip = db.query(Trip).filter(Trip.assignment_id == active_assignment.id).first()
        if not trip:
            trip = Trip(
                assignment_id=active_assignment.id,
                emergency_id=active_assignment.emergency_id,
                vehicle_id=active_assignment.vehicle_id or 1,
                driver_id=driver.id,
                status="NOT_STARTED"
            )
            db.add(trip)
            db.commit()
            db.refresh(trip)
    elif active_assignment:
        trip = active_assignment.trip

    past_trips = db.query(Trip).filter(Trip.driver_id == driver.id).order_by(Trip.created_at.desc()).limit(10).all()

    return templates.TemplateResponse(
        request=request,
        name="dashboards/driver_dashboard.html",
        context={
            "current_user": current_user,
            "driver": driver,
            "active_assignment": active_assignment,
            "has_active_mission": has_active_mission,
            "nearby_requests": nearby_requests,
            "trip": trip,
            "past_trips": past_trips
        },
        headers=NO_CACHE_HEADERS,
    )


@router.get("/driver/api/active-assignment")
def get_driver_active_assignment_api(
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
    if not driver:
        return JSONResponse({"has_active": False}, headers=NO_CACHE_HEADERS)

    active = _resolve_driver_active_assignment(db, driver)
    if not active:
        return JSONResponse({"has_active": False}, headers=NO_CACHE_HEADERS)

    emg = active.emergency
    return JSONResponse({
        "has_active": True,
        "is_pending": active.status == "PENDING",
        "assignment_id": active.id,
        "emergency_id": active.emergency_id,
        "status": active.status,
        "emergency_status": emg.current_status if emg else None,
        "category_name": emg.category.name if emg and emg.category else "Emergency",
        "priority_code": emg.priority.code if emg and emg.priority else "P1",
        "tracking_code": emg.tracking_code if emg else "",
        "pickup_address": emg.pickup_address if emg else "",
        "caller_name": emg.caller_name if emg else "",
        "caller_phone": emg.caller_phone if emg else "",
        "patient_condition": emg.patient_condition if emg else ""
    }, headers=NO_CACHE_HEADERS)


@router.post("/driver/requests/{emergency_id}/claim")
@router.post("/driver/requests/{emergency_id}/claim/")
@router.post("/driver/requests/{emergency_id}/accept")
@router.post("/driver/requests/{emergency_id}/accept/")
@router.post("/driver/assignments/claim/{emergency_id}")
async def claim_emergency_request(
    emergency_id: int,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    """
    Allows any on-duty driver to claim/accept a nearby open emergency request (Uber/Ola model).
    """
    driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
    if not driver:
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)

    emergency = db.query(EmergencyRequest).filter(EmergencyRequest.id == emergency_id).first()
    if not emergency:
        return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)

    if emergency.current_status in ["COMPLETED", "CANCELLED"]:
        return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)

    # Check if THIS driver already has an active accepted mission
    existing_driver_mission = _resolve_driver_active_assignment(db, driver)
    if existing_driver_mission and existing_driver_mission.status == "ACCEPTED":
        return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)

    # Check if another driver has already actively accepted it
    existing_accepted = db.query(VehicleAssignment).filter(
        VehicleAssignment.emergency_id == emergency.id,
        VehicleAssignment.status == "ACCEPTED"
    ).first()
    if existing_accepted and existing_accepted.driver_id != driver.id:
        return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)

    # Resolve active ambulance vehicle for this driver without stealing another driver's permanent vehicle
    vehicle = db.query(Vehicle).filter(
        Vehicle.current_driver_id == driver.id,
        Vehicle.operational_status == "ACTIVE",
        Vehicle.availability_status == "AVAILABLE",
    ).first()
    if not vehicle:
        vehicle = db.query(Vehicle).filter(
            Vehicle.current_driver_id == driver.id,
            Vehicle.operational_status == "ACTIVE",
        ).first()
    if not vehicle:
        vehicle = db.query(Vehicle).filter(
            Vehicle.provider_id == driver.provider_id,
            Vehicle.current_driver_id.is_(None),
            Vehicle.availability_status == "AVAILABLE",
            Vehicle.operational_status == "ACTIVE",
        ).first()
    if not vehicle:
        vehicle = db.query(Vehicle).filter(
            Vehicle.availability_status == "AVAILABLE",
            Vehicle.operational_status == "ACTIVE",
        ).first()
    if not vehicle:
        vehicle = db.query(Vehicle).filter(Vehicle.operational_status == "ACTIVE").first()

    if not vehicle:
        raise HTTPException(status_code=400, detail="No active ambulance vehicle found to assign.")

    now = datetime.now(timezone.utc)

    # Reuse an open PENDING assignment only if present; preserve past CANCELLED/REJECTED records cleanly
    assignment = db.query(VehicleAssignment).filter(
        VehicleAssignment.emergency_id == emergency.id,
        VehicleAssignment.status == "PENDING"
    ).order_by(VehicleAssignment.id.desc()).first()

    if assignment:
        old_vehicle = assignment.vehicle if (assignment.vehicle and assignment.vehicle.id != vehicle.id) else None
        assignment.driver_id = driver.id
        assignment.vehicle_id = vehicle.id
        assignment.status = "ACCEPTED"
        assignment.accepted_at = now
        assignment.override_reason = None
        if old_vehicle:
            old_vehicle.availability_status = "AVAILABLE"
    else:
        assignment = VehicleAssignment(
            emergency_id=emergency.id,
            vehicle_id=vehicle.id,
            driver_id=driver.id,
            status="ACCEPTED",
            assigned_at=now,
            accepted_at=now
        )
        db.add(assignment)
        db.flush()

    vehicle.availability_status = "ASSIGNED"
    if not vehicle.current_driver_id:
        vehicle.current_driver_id = driver.id

    _cancel_other_pending_assignments(db, emergency.id, assignment.id, vehicle.id)

    # Create or activate Trip
    trip = db.query(Trip).filter(Trip.assignment_id == assignment.id).first()
    if not trip:
        trip = Trip(
            assignment_id=assignment.id,
            emergency_id=emergency.id,
            vehicle_id=vehicle.id,
            driver_id=driver.id,
            status="NOT_STARTED"
        )
        db.add(trip)
    else:
        trip.driver_id = driver.id
        trip.vehicle_id = vehicle.id
        trip.status = "NOT_STARTED"

    # Transition emergency status to DRIVER_ACCEPTED
    try:
        emergency_service.update_status(
            db, emergency.id, "DRIVER_ACCEPTED", user=current_user, notes=f"Claimed and accepted by Paramedic {current_user.full_name}"
        )
    except Exception:
        emergency.current_status = "DRIVER_ACCEPTED"

    # Clear previous driver cancellation reason now that a new driver has accepted
    emergency.cancellation_reason = None
    db.commit()

    # Real-time WebSocket broadcast to citizen tracking room and dispatch console
    try:
        await ws_manager.broadcast_to_room(f"tracking_{emergency.id}", {
            "type": "DRIVER_ACCEPTED",
            "status": "DRIVER_ACCEPTED",
            "data": {
                "emergency_id": emergency.id,
                "vehicle_id": vehicle.id,
                "vehicle_plate": vehicle.registration_number,
                "vehicle_make": vehicle.make,
                "vehicle_model": vehicle.model,
                "driver_name": current_user.full_name,
                "driver_phone": current_user.phone_number or "108",
                "message": f"Driver {current_user.full_name} accepted your request! Ambulance is en route."
            }
        })
        await ws_manager.broadcast_dispatch("DRIVER_ACCEPTED", {
            "emergency_id": emergency.id,
            "vehicle_id": vehicle.id,
            "driver_name": current_user.full_name
        })
    except Exception:
        pass

    return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/driver/duty")
def get_driver_duty():
    return RedirectResponse("/driver/dashboard", status_code=status.HTTP_302_FOUND)


@router.post("/driver/duty")
def toggle_driver_duty(
    is_on_duty: Any = Form(...),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    duty_bool = str(is_on_duty).lower() in ["true", "1", "yes", "on"]
    vehicle_service.set_driver_duty_status(db, current_user, duty_bool)
    return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/driver/assignments/{assignment_id}/respond")
@router.get("/driver/assignments/{assignment_id}/respond/")
@router.get("/driver/assignments/respond")
@router.get("/driver/assignments/respond/")
def driver_respond_get_redirect(assignment_id: Optional[int] = None):
    return RedirectResponse("/driver/dashboard", status_code=status.HTTP_302_FOUND)


async def _broadcast_driver_cancelled(
    emergency_id: int,
    vehicle_id: Optional[int],
    driver_name: str,
    reason_text: str,
    cancel_note: str,
    now: datetime,
) -> None:
    try:
        await ws_manager.broadcast_to_room(f"tracking_{emergency_id}", {
            "type": "DRIVER_CANCELLED",
            "status": "SEARCHING_VEHICLES",
            "data": {
                "emergency_id": emergency_id,
                "status": "SEARCHING_VEHICLES",
                "driver_name": driver_name,
                "reason": reason_text,
                "cancellation_reason": cancel_note,
                "message": f"Driver {driver_name} cancelled: {reason_text}. Finding you another nearby ambulance...",
                "timestamp": now.isoformat()
            }
        })
        await ws_manager.broadcast_dispatch("DRIVER_REJECTED", {
            "emergency_id": emergency_id,
            "vehicle_id": vehicle_id,
            "driver_name": driver_name,
            "reason": reason_text
        })
    except Exception:
        pass


def _finalize_driver_cancellation(
    db: Session,
    emergency_id: int,
    driver_id: Optional[int],
    current_user: User,
    reason_text: str,
    now: datetime,
) -> tuple[str, str]:
    open_assigns = db.query(VehicleAssignment).filter(
        VehicleAssignment.emergency_id == emergency_id,
        VehicleAssignment.status.in_(["PENDING", "ACCEPTED"])
    ).all()
    for a in open_assigns:
        if driver_id is None or a.driver_id in (driver_id, None) or a.status == "PENDING":
            a.status = "CANCELLED"
            a.rejected_at = now
            a.override_reason = reason_text
            if a.vehicle:
                a.vehicle.availability_status = "AVAILABLE"
            if a.trip and a.trip.status not in ["COMPLETED", "CANCELLED"]:
                a.trip.status = "CANCELLED"

    open_trips = db.query(Trip).filter(
        Trip.emergency_id == emergency_id,
        Trip.status.notin_(["COMPLETED", "CANCELLED"])
    ).all()
    for t in open_trips:
        t.status = "CANCELLED"
        if t.vehicle:
            t.vehicle.availability_status = "AVAILABLE"

    emergency = db.query(EmergencyRequest).filter(EmergencyRequest.id == emergency_id).first()
    driver_name = current_user.full_name or "Driver"
    cancel_note = f"Driver {driver_name} cancelled: {reason_text}"

    if emergency and emergency.current_status not in ["COMPLETED", "CANCELLED"]:
        prev_status = emergency.current_status
        emergency.current_status = "SEARCHING_VEHICLES"
        emergency.cancellation_reason = cancel_note
        emergency_repository.log_status_history(
            db=db,
            emergency_id=emergency.id,
            from_status=prev_status,
            to_status="SEARCHING_VEHICLES",
            user_id=current_user.id,
            notes=cancel_note
        )

    return driver_name, cancel_note


@router.post("/driver/assignments/{assignment_id}/respond")
@router.post("/driver/assignments/{assignment_id}/respond/")
async def respond_to_assignment(
    assignment_id: int,
    action: str = Form(...),  # accept, reject, decline, cancel
    rejection_reason: Optional[str] = Form(None),
    reason: Optional[str] = Form(None),
    custom_reason: Optional[str] = Form(None),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    assignment = db.query(VehicleAssignment).filter(VehicleAssignment.id == assignment_id).first()
    if not assignment:
        return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)

    driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
    now = datetime.now(timezone.utc)
    norm_action = str(action).strip().lower()

    if norm_action == "accept":
        emergency = db.query(EmergencyRequest).filter(EmergencyRequest.id == assignment.emergency_id).first()
        if assignment.status in ["CANCELLED", "REJECTED", "COMPLETED"] or (
            emergency and emergency.current_status in ["COMPLETED", "CANCELLED", "SEARCHING_VEHICLES"]
        ):
            if assignment.status == "PENDING":
                assignment.status = "CANCELLED"
                db.commit()
            return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)

        other_accepted = db.query(VehicleAssignment).filter(
            VehicleAssignment.emergency_id == assignment.emergency_id,
            VehicleAssignment.id != assignment.id,
            VehicleAssignment.status == "ACCEPTED"
        ).first()
        if other_accepted and (not driver or other_accepted.driver_id != driver.id):
            assignment.status = "CANCELLED"
            db.commit()
            return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)

        if assignment.status == "ACCEPTED":
            _cancel_other_pending_assignments(db, assignment.emergency_id, assignment.id, assignment.vehicle_id)
            if emergency and emergency.current_status in ["SUBMITTED", "UNDER_REVIEW", "SEARCHING_VEHICLES", "VEHICLE_ASSIGNED"]:
                emergency.current_status = "DRIVER_ACCEPTED"
            db.commit()
            return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)

        assignment.status = "ACCEPTED"
        assignment.accepted_at = now
        if driver:
            assignment.driver_id = driver.id
            if assignment.vehicle:
                assignment.vehicle.availability_status = "ASSIGNED"
                if not assignment.vehicle.current_driver_id:
                    assignment.vehicle.current_driver_id = driver.id
            trip = db.query(Trip).filter(Trip.assignment_id == assignment.id).first()
            if trip:
                trip.driver_id = driver.id
                if trip.status == "CANCELLED":
                    trip.status = "NOT_STARTED"
            else:
                trip = Trip(
                    assignment_id=assignment.id,
                    emergency_id=assignment.emergency_id,
                    vehicle_id=assignment.vehicle_id or 1,
                    driver_id=driver.id,
                    status="NOT_STARTED"
                )
                db.add(trip)

        _cancel_other_pending_assignments(db, assignment.emergency_id, assignment.id, assignment.vehicle_id)

        try:
            emergency_service.update_status(db, assignment.emergency_id, "DRIVER_ACCEPTED", user=current_user, notes="Driver confirmed assignment acceptance.")
        except Exception as e:
            logger.warning(f"Driver accept assignment status notice: {e}")
            if emergency and emergency.current_status in ["VEHICLE_ASSIGNED", "SEARCHING_VEHICLES", "SUBMITTED"]:
                emergency.current_status = "DRIVER_ACCEPTED"

        if assignment.emergency:
            assignment.emergency.cancellation_reason = None

        db.commit()

        try:
            await ws_manager.broadcast_dispatch("DRIVER_ACCEPTED", {
                "emergency_id": assignment.emergency_id,
                "vehicle_id": assignment.vehicle_id,
                "driver_name": current_user.full_name
            })
            await ws_manager.broadcast_to_room(f"tracking_{assignment.emergency_id}", {
                "type": "DRIVER_ACCEPTED",
                "status": "DRIVER_ACCEPTED",
                "data": {
                    "emergency_id": assignment.emergency_id,
                    "driver_name": current_user.full_name,
                    "vehicle_plate": assignment.vehicle.registration_number if assignment.vehicle else "Ambulance"
                }
            })
        except Exception:
            pass
    else:
        if assignment.status in ["CANCELLED", "REJECTED", "COMPLETED"]:
            return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)

        reason_text = (
            (custom_reason.strip() if custom_reason and custom_reason.strip() else None) or
            (reason.strip() if reason and reason.strip() else None) or
            (rejection_reason.strip() if rejection_reason and rejection_reason.strip() else None) or
            "Driver unavailable or route obstructed"
        )
        driver_name, cancel_note = _finalize_driver_cancellation(
            db,
            emergency_id=assignment.emergency_id,
            driver_id=driver.id if driver else assignment.driver_id,
            current_user=current_user,
            reason_text=reason_text,
            now=now,
        )
        db.commit()

        await _broadcast_driver_cancelled(
            assignment.emergency_id,
            assignment.vehicle_id,
            driver_name,
            reason_text,
            cancel_note,
            now,
        )

    return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/driver/trip/{trip_id}/cancel")
@router.get("/driver/trip/{trip_id}/cancel/")
@router.get("/driver/trip/cancel")
@router.get("/driver/trip/cancel/")
def driver_cancel_trip_get(trip_id: Optional[str] = None):
    return RedirectResponse("/driver/dashboard", status_code=status.HTTP_302_FOUND)


@router.post("/driver/trip/{trip_id}/cancel")
@router.post("/driver/trip/{trip_id}/cancel/")
@router.post("/driver/trip/cancel")
@router.post("/driver/trip/cancel/")
async def driver_cancel_trip(
    trip_id: Optional[str] = None,
    rejection_reason: Optional[str] = Form(None),
    reason: Optional[str] = Form(None),
    custom_reason: Optional[str] = Form(None),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    """
    Allows a driver to cancel/abort an active ride after accepting (e.g. breakdown, road block).
    """
    driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
    if not driver:
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)

    trip = None
    if trip_id and str(trip_id).isdigit():
        trip = db.query(Trip).filter(Trip.id == int(trip_id)).first()
    if not trip:
        trip = db.query(Trip).filter(
            Trip.driver_id == driver.id,
            Trip.status.notin_(["COMPLETED", "CANCELLED"])
        ).order_by(Trip.id.desc()).first()

    if not trip:
        return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)

    now = datetime.now(timezone.utc)
    reason_text = (
        (custom_reason.strip() if custom_reason and custom_reason.strip() else None) or
        (reason.strip() if reason and reason.strip() else None) or
        (rejection_reason.strip() if rejection_reason and rejection_reason.strip() else None) or
        "Driver cancelled active emergency ride"
    )

    trip.status = "CANCELLED"
    if trip.vehicle:
        trip.vehicle.availability_status = "AVAILABLE"

    driver_name, cancel_note = _finalize_driver_cancellation(
        db,
        emergency_id=trip.emergency_id,
        driver_id=driver.id,
        current_user=current_user,
        reason_text=reason_text,
        now=now,
    )
    db.commit()

    await _broadcast_driver_cancelled(
        trip.emergency_id,
        trip.vehicle_id,
        driver_name,
        reason_text,
        cancel_note,
        now,
    )

    return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/driver/trip/{trip_id}/advance")
@router.get("/driver/trip/advance")
def driver_advance_get_redirect():
    return RedirectResponse("/driver/dashboard", status_code=status.HTTP_302_FOUND)


@router.post("/driver/trip/{trip_id}/advance")
@router.post("/driver/trip/{trip_id}/advance/")
@router.post("/driver/trip/advance")
@router.post("/driver/trip/advance/")
async def advance_trip_status(
    trip_id: Optional[str] = None,
    next_status: str = Form(...),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
    trip = None

    # 1. Resolve trip if numeric trip_id passed
    if trip_id and str(trip_id).isdigit():
        t_id = int(trip_id)
        trip = db.query(Trip).filter(Trip.id == t_id).first()
        if not trip:
            trip = db.query(Trip).filter(
                (Trip.assignment_id == t_id) | (Trip.emergency_id == t_id)
            ).first()

    # 2. Fallback to active assignment/trip for this driver
    if not trip and driver:
        active_assign = db.query(VehicleAssignment).filter(
            VehicleAssignment.driver_id == driver.id,
            VehicleAssignment.status == "ACCEPTED"
        ).order_by(VehicleAssignment.id.desc()).first()

        if active_assign:
            if active_assign.emergency and active_assign.emergency.current_status in ["COMPLETED", "CANCELLED"]:
                active_assign.status = "COMPLETED" if active_assign.emergency.current_status == "COMPLETED" else "CANCELLED"
                db.commit()
                active_assign = None
            elif active_assign.trip:
                trip = active_assign.trip
            else:
                trip = Trip(
                    assignment_id=active_assign.id,
                    emergency_id=active_assign.emergency_id,
                    vehicle_id=active_assign.vehicle_id or 1,
                    driver_id=driver.id,
                    status="NOT_STARTED"
                )
                db.add(trip)
                db.commit()
                db.refresh(trip)

        if not trip:
            trip = db.query(Trip).filter(
                Trip.driver_id == driver.id,
                Trip.status.notin_(["COMPLETED", "CANCELLED"])
            ).order_by(Trip.id.desc()).first()
            if trip and trip.emergency and trip.emergency.current_status in ["COMPLETED", "CANCELLED"]:
                trip.status = trip.emergency.current_status
                db.commit()
                trip = None

    if not trip:
        # Graceful fallback: return to driver dashboard instead of 404
        return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)

    if trip.emergency and trip.emergency.current_status in ["COMPLETED", "CANCELLED"]:
        trip.status = trip.emergency.current_status
        db.commit()
        return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)

    now = datetime.now(timezone.utc)
    old_status = trip.status
    trip.status = next_status

    if next_status == "EN_ROUTE_TO_PICKUP":
        trip.started_at = now
    elif next_status == "ARRIVED_AT_PICKUP":
        trip.arrived_pickup_at = now
    elif next_status == "PATIENT_ONBOARD":
        trip.patient_boarded_at = now
    elif next_status == "EN_ROUTE_TO_DESTINATION":
        trip.arrived_destination_at = now
    elif next_status == "COMPLETED":
        trip.completed_at = now
        assignment = db.query(VehicleAssignment).filter(VehicleAssignment.id == trip.assignment_id).first()
        if assignment:
            assignment.status = "COMPLETED"
        if trip.vehicle:
            trip.vehicle.availability_status = "AVAILABLE"

    # Also sync emergency request status safely
    try:
        emergency_service.update_status(
            db, trip.emergency_id, next_status, user=current_user, notes=f"Driver marked trip step: {next_status}"
        )
    except Exception:
        # Safe fallback if transition was already applied or emergency was transitioned
        pass

    db.commit()

    # Broadcast to room and dispatchers
    try:
        await ws_manager.broadcast_to_room(f"tracking_{trip.emergency_id}", {
            "type": "TRIP_PROGRESS",
            "data": {
                "trip_id": trip.id,
                "emergency_id": trip.emergency_id,
                "status": next_status,
                "timestamp": now.isoformat()
            }
        })

        await ws_manager.broadcast_dispatch("TRIP_STEP_CHANGED", {
            "emergency_id": trip.emergency_id,
            "trip_id": trip.id,
            "status": next_status
        })
    except Exception:
        pass

    return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)
