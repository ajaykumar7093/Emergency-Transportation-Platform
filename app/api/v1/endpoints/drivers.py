from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.permissions import get_current_user, require_role, require_any_role
from app.models.provider import Driver
from app.models.user import User
from app.services.vehicle.vehicle_service import vehicle_service

router = APIRouter()


@router.patch("/duty")
def set_duty_status(
    is_on_duty: bool,
    current_user: User = Depends(require_role("driver")),
    db: Session = Depends(get_db)
):
    driver = vehicle_service.set_driver_duty_status(db, current_user, is_on_duty)
    return {
        "driver_id": driver.id,
        "is_on_duty": driver.is_on_duty,
        "message": f"Duty status updated to {'ON DUTY' if is_on_duty else 'OFF DUTY'}."
    }


@router.get("/me/assignment")
def get_my_active_assignment(
    current_user: User = Depends(require_role("driver")),
    db: Session = Depends(get_db)
):
    driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
    if not driver:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Driver profile not found.")

    assignment = None
    for a in driver.assignments:
        if a.status in ["PENDING", "ACCEPTED"]:
            assignment = a
            break

    if not assignment:
        return {"has_active_assignment": False, "assignment": None}

    return {
        "has_active_assignment": True,
        "assignment": {
            "id": assignment.id,
            "emergency_id": assignment.emergency_id,
            "tracking_code": assignment.emergency.tracking_code,
            "category": assignment.emergency.category.name if assignment.emergency.category else "",
            "priority": assignment.emergency.priority.code if assignment.emergency.priority else "",
            "caller_name": assignment.emergency.caller_name,
            "caller_phone": assignment.emergency.caller_phone,
            "patient_name": assignment.emergency.patient_name,
            "pickup_address": assignment.emergency.pickup_address,
            "pickup_lat": assignment.emergency.pickup_latitude,
            "pickup_lon": assignment.emergency.pickup_longitude,
            "destination_address": assignment.emergency.destination_address,
            "destination_lat": assignment.emergency.destination_latitude,
            "destination_lon": assignment.emergency.destination_longitude,
            "current_status": assignment.emergency.current_status,
            "assigned_at": assignment.assigned_at.isoformat()
        }
    }
