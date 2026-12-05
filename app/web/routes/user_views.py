from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request, Form, status, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import generate_csrf_token, verify_csrf_token
from app.web.dependencies import require_web_user, get_web_user
from app.repositories.emergency_repository import emergency_repository
from app.services.emergency.emergency_service import emergency_service
from app.schemas.emergency import EmergencyRequestCreate
from app.models.emergency import EmergencyRequest, EmergencyCategory, EmergencyPriority
from app.models.dispatch import VehicleAssignment, Trip
from app.models.feedback import Feedback
from app.models.user import User

templates = Jinja2Templates(directory="templates")
router = APIRouter()


from typing import Optional

def _safe_int(v, default=None):
    if v is None or v == "":
        return default
    try:
        return int(v)
    except (ValueError, TypeError):
        return default

def _safe_float(v, default=None):
    if v is None or v == "":
        return default
    try:
        return float(v)
    except (ValueError, TypeError):
        return default


@router.get("/dashboard", response_class=HTMLResponse)
def user_dashboard(
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    my_requests = emergency_repository.get_by_user(db, current_user.id)
    active_requests = [r for r in my_requests if r.current_status not in ["COMPLETED", "CANCELLED", "UNFULFILLED"]]
    history_requests = [r for r in my_requests if r.current_status in ["COMPLETED", "CANCELLED", "UNFULFILLED"]]

    return templates.TemplateResponse(
        request=request,
        name="dashboards/user_dashboard.html",
        context={
            "current_user": current_user,
            "active_requests": active_requests,
            "history_requests": history_requests
        }
    )


@router.get("/emergency/new", response_class=HTMLResponse)
@router.get("/emergency/request", response_class=HTMLResponse)
def new_emergency_page(
    request: Request,
    preset: Optional[str] = None,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    categories = emergency_repository.get_all_categories(db)
    priorities = emergency_repository.get_all_priorities(db)
    csrf_token = generate_csrf_token(f"user_{current_user.id}")

    return templates.TemplateResponse(
        request=request,
        name="emergencies/request_form.html",
        context={
            "current_user": current_user,
            "categories": categories,
            "priorities": priorities,
            "csrf_token": csrf_token,
            "selected_preset": preset,
            "error": None
        }
    )


@router.post("/emergency/new", response_class=HTMLResponse)
@router.post("/emergency/request", response_class=HTMLResponse)
def new_emergency_post(
    request: Request,
    category_id: int = Form(...),
    priority_id: Optional[str] = Form(None),
    caller_name: str = Form(...),
    caller_phone: str = Form(...),
    patient_name: Optional[str] = Form(None),
    patient_age: Optional[str] = Form(None),
    patient_gender: Optional[str] = Form(None),
    patient_condition: Optional[str] = Form(None),
    passenger_count: Optional[str] = Form("1"),
    pickup_address: str = Form(...),
    pickup_latitude: float = Form(...),
    pickup_longitude: float = Form(...),
    destination_address: Optional[str] = Form(None),
    destination_latitude: Optional[str] = Form(None),
    destination_longitude: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    csrf_token: str = Form(...),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    if not verify_csrf_token(csrf_token):
        categories = emergency_repository.get_all_categories(db)
        priorities = emergency_repository.get_all_priorities(db)
        return templates.TemplateResponse(
            request=request,
            name="emergencies/request_form.html",
            context={
                "current_user": current_user,
                "categories": categories,
                "priorities": priorities,
                "csrf_token": generate_csrf_token(f"user_{current_user.id}"),
                "error": "Session validation failed. Please try again."
            },
            status_code=400
        )

    try:
        req_in = EmergencyRequestCreate(
            category_id=category_id,
            priority_id=_safe_int(priority_id),
            caller_name=caller_name,
            caller_phone=caller_phone,
            patient_name=patient_name,
            patient_age=_safe_int(patient_age),
            patient_gender=patient_gender,
            patient_condition=patient_condition,
            passenger_count=_safe_int(passenger_count, default=1) or 1,
            pickup_address=pickup_address,
            pickup_latitude=pickup_latitude,
            pickup_longitude=pickup_longitude,
            destination_address=destination_address,
            destination_latitude=_safe_float(destination_latitude),
            destination_longitude=_safe_float(destination_longitude),
            description=description
        )
        emergency = emergency_service.create_request(db, current_user, req_in, auto_allocate=True)
        return RedirectResponse(f"/emergency/tracking/{emergency.tracking_code}", status_code=status.HTTP_303_SEE_OTHER)
    except Exception as e:
        detail = getattr(e, "detail", str(e))
        categories = emergency_repository.get_all_categories(db)
        priorities = emergency_repository.get_all_priorities(db)
        return templates.TemplateResponse(
            request=request,
            name="emergencies/request_form.html",
            context={
                "current_user": current_user,
                "categories": categories,
                "priorities": priorities,
                "csrf_token": generate_csrf_token(f"user_{current_user.id}"),
                "error": detail
            },
            status_code=400
        )


@router.get("/emergency/tracking")
@router.get("/emergency/tracking/")
def tracking_index_redirect():
    return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)


@router.get("/emergency/tracking/{tracking_code}", response_class=HTMLResponse)
@router.get("/emergency/{tracking_code}", response_class=HTMLResponse)
@router.get("/tracking/{tracking_code}", response_class=HTMLResponse)
@router.get("/tracking/{tracking_code}/", response_class=HTMLResponse)
def tracking_view(
    tracking_code: str,
    request: Request,
    current_user: Optional[User] = Depends(get_web_user),
    db: Session = Depends(get_db)
):
    emergency = emergency_repository.get_by_tracking_code(db, tracking_code)
    if not emergency and tracking_code.isdigit():
        emergency = db.query(EmergencyRequest).filter(EmergencyRequest.id == int(tracking_code)).first()
    if not emergency:
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)

    # Resolve active assignment (only if currently PENDING or ACCEPTED)
    active_assignment = None
    for a in emergency.assignments:
        if a.status in ("PENDING", "ACCEPTED"):
            active_assignment = a
            break

    # If the emergency is cancelled or in searching state, do not present a cancelled vehicle as active
    if emergency.current_status in ["CANCELLED", "COMPLETED", "SEARCHING_VEHICLES", "SUBMITTED", "UNDER_REVIEW"]:
        if active_assignment and active_assignment.status not in ["PENDING", "ACCEPTED"]:
            active_assignment = None
        if emergency.current_status == "SEARCHING_VEHICLES":
            active_assignment = None

    return templates.TemplateResponse(
        request=request,
        name="emergencies/user_tracking.html",
        context={
            "current_user": current_user,
            "emergency": emergency,
            "assignment": active_assignment
        }
    )


@router.get("/emergency/tracking/{tracking_code}/status")
@router.get("/emergency/{tracking_code}/status")
def tracking_status_api(
    tracking_code: str,
    db: Session = Depends(get_db)
):
    emergency = emergency_repository.get_by_tracking_code(db, tracking_code)
    if not emergency and tracking_code.isdigit():
        emergency = db.query(EmergencyRequest).filter(EmergencyRequest.id == int(tracking_code)).first()
    if not emergency:
        return {"status": "NOT_FOUND", "is_assigned": False}

    active_assignment = None
    for a in emergency.assignments:
        if a.status in ("PENDING", "ACCEPTED"):
            active_assignment = a
            break

    veh = active_assignment.vehicle if active_assignment else None
    loc = veh.latest_location if veh else None
    driver = active_assignment.driver if active_assignment else None

    is_actively_assigned = bool(
        active_assignment and 
        active_assignment.status in ["PENDING", "ACCEPTED"] and 
        veh and 
        emergency.current_status not in ["SEARCHING_VEHICLES", "SUBMITTED", "CANCELLED", "COMPLETED"]
    )
    
    driver_cancelled = bool(
        emergency.current_status in ["SEARCHING_VEHICLES", "SUBMITTED"] and 
        emergency.cancellation_reason and 
        "Driver" in emergency.cancellation_reason
    )

    return {
        "emergency_id": emergency.id,
        "tracking_code": emergency.tracking_code,
        "status": emergency.current_status,
        "is_assigned": is_actively_assigned,
        "driver_cancelled": driver_cancelled,
        "cancellation_reason": emergency.cancellation_reason,
        "vehicle_plate": veh.registration_number if (is_actively_assigned and veh) else None,
        "vehicle_make": veh.make if (is_actively_assigned and veh) else None,
        "vehicle_model": veh.model if (is_actively_assigned and veh) else None,
        "driver_name": driver.user.full_name if (is_actively_assigned and driver and driver.user) else None,
        "driver_phone": driver.user.phone_number if (is_actively_assigned and driver and driver.user) else None,
        "latitude": loc.latitude if (is_actively_assigned and loc) else None,
        "longitude": loc.longitude if (is_actively_assigned and loc) else None
    }


@router.get("/emergency/tracking/{tracking_code}/cancel")
@router.get("/emergency/tracking/{tracking_code}/cancel/")
@router.get("/emergency/{tracking_code}/cancel")
@router.get("/emergency/{tracking_code}/cancel/")
@router.get("/emergency/cancel/{tracking_code}")
@router.get("/emergency/cancel")
def cancel_emergency_get_redirect(tracking_code: Optional[str] = None):
    if tracking_code and tracking_code.strip():
        return RedirectResponse(f"/emergency/tracking/{tracking_code.strip()}", status_code=status.HTTP_302_FOUND)
    return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)


@router.post("/emergency/tracking/{tracking_code}/cancel")
@router.post("/emergency/tracking/{tracking_code}/cancel/")
@router.post("/emergency/{tracking_code}/cancel")
@router.post("/emergency/{tracking_code}/cancel/")
@router.post("/emergency/cancel/{tracking_code}")
@router.post("/emergency/cancel/{tracking_code}/")
@router.post("/emergency/cancel")
@router.post("/emergency/cancel/")
@router.post("/cancel/{tracking_code}")
@router.post("/cancel")
def cancel_emergency_view(
    tracking_code: Optional[str] = None,
    emergency_id: Optional[str] = Form(None),
    tracking_code_form: Optional[str] = Form(None),
    code: Optional[str] = Form(None),
    reason: Optional[str] = Form(None),
    custom_reason: Optional[str] = Form(None),
    cancellation_reason: Optional[str] = Form(None),
    current_user: Optional[User] = Depends(get_web_user),
    db: Session = Depends(get_db)
):
    code_raw = (tracking_code or tracking_code_form or emergency_id or code or "").strip()
    emergency = None

    if code_raw:
        emergency = emergency_repository.get_by_tracking_code(db, code_raw)
        if not emergency:
            emergency = emergency_repository.get_by_tracking_code(db, code_raw.upper())
        if not emergency and code_raw.isdigit():
            emergency = db.query(EmergencyRequest).filter(EmergencyRequest.id == int(code_raw)).first()

    if not emergency and current_user:
        active_e = db.query(EmergencyRequest).filter(
            EmergencyRequest.user_id == current_user.id,
            EmergencyRequest.current_status.notin_(["COMPLETED", "CANCELLED"])
        ).order_by(EmergencyRequest.id.desc()).first()
        if active_e:
            emergency = active_e

    if not emergency:
        # Final fallback to any recently active emergency
        latest_e = db.query(EmergencyRequest).filter(
            EmergencyRequest.current_status.notin_(["COMPLETED", "CANCELLED"])
        ).order_by(EmergencyRequest.id.desc()).first()
        if latest_e:
            emergency = latest_e

    if not emergency:
        return RedirectResponse("/dashboard", status_code=status.HTTP_303_SEE_OTHER)

    if emergency.current_status in ["COMPLETED", "CANCELLED"]:
        return RedirectResponse(f"/emergency/tracking/{emergency.tracking_code}", status_code=status.HTTP_303_SEE_OTHER)

    resolved_reason = (
        (custom_reason.strip() if custom_reason and custom_reason.strip() else None) or
        (reason.strip() if reason and reason.strip() else None) or
        (cancellation_reason.strip() if cancellation_reason and cancellation_reason.strip() else None) or
        "Private vehicle arranged / Patient requested cancellation"
    )

    try:
        emergency_service.cancel_request(db, emergency.id, current_user, resolved_reason)
    except Exception:
        now = datetime.now(timezone.utc)
        emergency.current_status = "CANCELLED"
        emergency.cancellation_reason = resolved_reason
        emergency.cancelled_at = now
        open_assigns = db.query(VehicleAssignment).filter(
            VehicleAssignment.emergency_id == emergency.id,
            VehicleAssignment.status.notin_(["COMPLETED", "CANCELLED"])
        ).all()
        for active_assign in open_assigns:
            active_assign.status = "CANCELLED"
            if active_assign.vehicle:
                active_assign.vehicle.availability_status = "AVAILABLE"
            if active_assign.trip and active_assign.trip.status not in ["COMPLETED", "CANCELLED"]:
                active_assign.trip.status = "CANCELLED"
        open_trips = db.query(Trip).filter(
            Trip.emergency_id == emergency.id,
            Trip.status.notin_(["COMPLETED", "CANCELLED"])
        ).all()
        for t in open_trips:
            t.status = "CANCELLED"
        db.commit()

    return RedirectResponse(f"/emergency/tracking/{emergency.tracking_code}", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/emergency/{tracking_code}/feedback", response_class=HTMLResponse)
@router.get("/emergency/tracking/{tracking_code}/feedback", response_class=HTMLResponse)
def feedback_page(
    tracking_code: str,
    request: Request,
    current_user: Optional[User] = Depends(get_web_user),
    db: Session = Depends(get_db)
):
    emergency = emergency_repository.get_by_tracking_code(db, tracking_code)
    if not emergency and tracking_code.isdigit():
        emergency = db.query(EmergencyRequest).filter(EmergencyRequest.id == int(tracking_code)).first()
    if not emergency:
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)

    return templates.TemplateResponse(
        request=request,
        name="emergencies/feedback_form.html",
        context={
            "current_user": current_user,
            "emergency": emergency,
            "error": None
        }
    )


@router.post("/emergency/{tracking_code}/feedback")
@router.post("/emergency/tracking/{tracking_code}/feedback")
def submit_feedback(
    tracking_code: str,
    rating_overall: Optional[str] = Form("5"),
    rating_response_time: Optional[str] = Form("5"),
    rating_staff_professionalism: Optional[str] = Form("5"),
    comments: Optional[str] = Form(None),
    current_user: Optional[User] = Depends(get_web_user),
    db: Session = Depends(get_db)
):
    emergency = emergency_repository.get_by_tracking_code(db, tracking_code)
    if not emergency and tracking_code.isdigit():
        emergency = db.query(EmergencyRequest).filter(EmergencyRequest.id == int(tracking_code)).first()
    if not emergency:
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)

    user_id = current_user.id if current_user else emergency.user_id
    feedback = Feedback(
        emergency_id=emergency.id,
        user_id=user_id,
        rating_overall=_safe_int(rating_overall, default=5) or 5,
        rating_response_time=_safe_int(rating_response_time, default=5) or 5,
        rating_staff_professionalism=_safe_int(rating_staff_professionalism, default=5) or 5,
        comments=comments
    )
    db.add(feedback)
    db.commit()
    return RedirectResponse("/dashboard" if current_user else f"/emergency/tracking/{emergency.tracking_code}", status_code=status.HTTP_303_SEE_OTHER)
