from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request, Form, status, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.web.dependencies import require_web_user
from app.models.provider import Driver
from app.models.dispatch import VehicleAssignment, Trip
from app.models.emergency import EmergencyRequest
from app.models.user import User
from app.services.vehicle.vehicle_service import vehicle_service
from app.services.emergency.emergency_service import emergency_service
from app.websocket.connection_manager import ws_manager

templates = Jinja2Templates(directory="templates")
router = APIRouter()


@router.get("/driver/dashboard", response_class=HTMLResponse)
def driver_dashboard(
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
    if not driver:
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)

    # Active assignment
    active_assignment = None
    for a in driver.assignments:
        if a.status in ["PENDING", "ACCEPTED"]:
            active_assignment = a
            break

    # History
    past_trips = db.query(Trip).filter(Trip.driver_id == driver.id).order_by(Trip.created_at.desc()).limit(10).all()

    return templates.TemplateResponse(
        request=request,
        name="dashboards/driver_dashboard.html",
        context={
            "current_user": current_user,
            "driver": driver,
            "active_assignment": active_assignment,
            "past_trips": past_trips
        }
    )


@router.post("/driver/duty")
def toggle_driver_duty(
    is_on_duty: bool = Form(...),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    vehicle_service.set_driver_duty_status(db, current_user, is_on_duty)
    return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/driver/assignments/{assignment_id}/respond")
async def respond_to_assignment(
    assignment_id: int,
    action: str = Form(...),  # accept or reject
    rejection_reason: str = Form(None),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    assignment = db.query(VehicleAssignment).filter(VehicleAssignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    now = datetime.now(timezone.utc)
    if action == "accept":
        assignment.status = "ACCEPTED"
        assignment.accepted_at = now
        emergency_service.update_status(db, assignment.emergency_id, "DRIVER_ACCEPTED", user=current_user, notes="Driver confirmed assignment acceptance.")
        
        await ws_manager.broadcast_dispatch("DRIVER_ACCEPTED", {
            "emergency_id": assignment.emergency_id,
            "vehicle_id": assignment.vehicle_id,
            "driver_name": current_user.full_name
        })
    else:
        assignment.status = "REJECTED"
        assignment.rejected_at = now
        # Reopen emergency for searching vehicles
        emergency_service.update_status(db, assignment.emergency_id, "SEARCHING_VEHICLES", user=current_user, notes=f"Driver rejected: {rejection_reason}")
        if assignment.vehicle:
            assignment.vehicle.availability_status = "AVAILABLE"

    db.commit()
    return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/driver/trip/{trip_id}/advance")
async def advance_trip_status(
    trip_id: int,
    next_status: str = Form(...),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip record not found")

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

    # Also sync emergency request status
    emergency_service.update_status(
        db, trip.emergency_id, next_status, user=current_user, notes=f"Driver marked trip step: {next_status}"
    )

    db.commit()

    # Broadcast to room and dispatchers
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

    return RedirectResponse("/driver/dashboard", status_code=status.HTTP_303_SEE_OTHER)
