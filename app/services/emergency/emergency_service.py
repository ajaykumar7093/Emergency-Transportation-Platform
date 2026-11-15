from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.core.security import generate_tracking_code
from app.core.logging import logger
from app.models.emergency import EmergencyRequest, EmergencyCategory, EmergencyPriority
from app.models.vehicle import Vehicle
from app.models.dispatch import VehicleAssignment, Trip
from app.models.notification import Notification
from app.models.user import User
from app.repositories.emergency_repository import emergency_repository
from app.repositories.dispatch_repository import dispatch_repository
from app.schemas.emergency import EmergencyRequestCreate


VALID_TRANSITIONS = {
    "SUBMITTED": ["UNDER_REVIEW", "SEARCHING_VEHICLES", "VEHICLE_ASSIGNED", "CANCELLED", "UNFULFILLED"],
    "UNDER_REVIEW": ["SEARCHING_VEHICLES", "VEHICLE_ASSIGNED", "CANCELLED", "UNFULFILLED"],
    "SEARCHING_VEHICLES": ["VEHICLE_ASSIGNED", "CANCELLED", "UNFULFILLED"],
    "VEHICLE_ASSIGNED": ["DRIVER_ACCEPTED", "EN_ROUTE_TO_PICKUP", "CANCELLED"],
    "DRIVER_ACCEPTED": ["EN_ROUTE_TO_PICKUP", "CANCELLED"],
    "EN_ROUTE_TO_PICKUP": ["ARRIVED_AT_PICKUP", "CANCELLED"],
    "ARRIVED_AT_PICKUP": ["PATIENT_ONBOARD", "CANCELLED"],
    "PATIENT_ONBOARD": ["EN_ROUTE_TO_DESTINATION", "COMPLETED"],
    "EN_ROUTE_TO_DESTINATION": ["COMPLETED"],
    "COMPLETED": [],
    "CANCELLED": [],
    "UNFULFILLED": ["SEARCHING_VEHICLES"]
}


class EmergencyService:
    def create_request(
        self,
        db: Session,
        user: User,
        req_in: EmergencyRequestCreate
    ) -> EmergencyRequest:
        category = emergency_repository.get_category_by_id(db, req_in.category_id)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency category not found.")

        # Determine priority: explicit or category default
        priority_id = req_in.priority_id or category.default_priority_id
        priority = emergency_repository.get_priority_by_id(db, priority_id)
        if not priority:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency priority not found.")

        tracking_code = generate_tracking_code()
        now = datetime.now(timezone.utc)

        emergency = EmergencyRequest(
            tracking_code=tracking_code,
            user_id=user.id,
            category_id=category.id,
            priority_id=priority.id,
            description=req_in.description,
            caller_name=req_in.caller_name,
            caller_phone=req_in.caller_phone,
            patient_name=req_in.patient_name,
            patient_age=req_in.patient_age,
            patient_gender=req_in.patient_gender,
            patient_condition=req_in.patient_condition,
            passenger_count=req_in.passenger_count,
            pickup_address=req_in.pickup_address,
            pickup_latitude=req_in.pickup_latitude,
            pickup_longitude=req_in.pickup_longitude,
            destination_address=req_in.destination_address,
            destination_latitude=req_in.destination_latitude,
            destination_longitude=req_in.destination_longitude,
            current_status="SUBMITTED",
            requested_at=now
        )
        db.add(emergency)
        db.flush()

        # Log initial history
        emergency_repository.log_status_history(
            db=db,
            emergency_id=emergency.id,
            from_status=None,
            to_status="SUBMITTED",
            user_id=user.id,
            notes=f"Emergency request submitted by {user.full_name} ({priority.name})"
        )

        # Create user confirmation notification
        notif = Notification(
            user_id=user.id,
            title=f"Emergency Request Submitted - {tracking_code}",
            message=f"Your request for {category.name} has been received. Dispatchers are locating the nearest vehicle.",
            notification_type="EMERGENCY_SUBMITTED",
            channel="IN_APP",
            metadata_json={"emergency_id": emergency.id, "tracking_code": tracking_code}
        )
        db.add(notif)

        db.commit()
        db.refresh(emergency)
        logger.info(f"Emergency request created: {tracking_code} (User #{user.id}, Priority: {priority.code})")
        return emergency

    def update_status(
        self,
        db: Session,
        emergency_id: int,
        new_status: str,
        user: Optional[User] = None,
        notes: Optional[str] = None
    ) -> EmergencyRequest:
        emergency = db.query(EmergencyRequest).filter(
            EmergencyRequest.id == emergency_id
        ).with_for_update().first()

        if not emergency:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency request not found.")

        old_status = emergency.current_status
        if old_status == new_status:
            return emergency

        # Validate allowed transitions
        allowed = VALID_TRANSITIONS.get(old_status, [])
        # Admin/Dispatcher override allows any transition except from completed/cancelled unless unfulfilling
        is_privileged = user and (user.has_role("admin") or user.has_role("dispatcher"))
        if new_status not in allowed and not is_privileged:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Illegal state transition from '{old_status}' to '{new_status}'."
            )

        now = datetime.now(timezone.utc)
        emergency.current_status = new_status

        # Update specific milestone timestamps
        if new_status == "ARRIVED_AT_PICKUP" and not emergency.pickup_arrived_at:
            emergency.pickup_arrived_at = now
        elif new_status == "COMPLETED" and not emergency.completed_at:
            emergency.completed_at = now
            # Complete active trip and free vehicle
            active_assign = dispatch_repository.get_assignment_by_emergency_id(db, emergency.id)
            if active_assign:
                active_assign.status = "COMPLETED"
                if active_assign.vehicle:
                    active_assign.vehicle.availability_status = "AVAILABLE"
                if active_assign.trip:
                    active_assign.trip.status = "COMPLETED"
                    active_assign.trip.completed_at = now
        elif new_status == "CANCELLED" and not emergency.cancelled_at:
            emergency.cancelled_at = now
            emergency.cancellation_reason = notes
            # Release assigned vehicle
            active_assign = dispatch_repository.get_assignment_by_emergency_id(db, emergency.id)
            if active_assign:
                active_assign.status = "CANCELLED"
                if active_assign.vehicle:
                    active_assign.vehicle.availability_status = "AVAILABLE"
                if active_assign.trip:
                    active_assign.trip.status = "CANCELLED"

        emergency_repository.log_status_history(
            db=db,
            emergency_id=emergency.id,
            from_status=old_status,
            to_status=new_status,
            user_id=user.id if user else None,
            notes=notes
        )

        db.commit()
        db.refresh(emergency)
        return emergency

    def cancel_request(
        self,
        db: Session,
        emergency_id: int,
        user: User,
        reason: str
    ) -> EmergencyRequest:
        emergency = db.query(EmergencyRequest).filter(
            EmergencyRequest.id == emergency_id
        ).first()

        if not emergency:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency request not found.")

        # Check ownership or admin/dispatcher privileges
        is_owner = emergency.user_id == user.id
        is_dispatcher = user.has_role("admin") or user.has_role("dispatcher")
        if not (is_owner or is_dispatcher):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to cancel this request.")

        # If already onboard or completed, cannot cancel
        if emergency.current_status in ["PATIENT_ONBOARD", "EN_ROUTE_TO_DESTINATION", "COMPLETED"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot cancel emergency once in '{emergency.current_status}' state."
            )

        return self.update_status(db, emergency_id, "CANCELLED", user=user, notes=f"Cancelled: {reason}")


emergency_service = EmergencyService()
