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
    "SUBMITTED": ["UNDER_REVIEW", "SEARCHING_VEHICLES", "VEHICLE_ASSIGNED", "DRIVER_ACCEPTED", "CANCELLED", "UNFULFILLED"],
    "UNDER_REVIEW": ["SEARCHING_VEHICLES", "VEHICLE_ASSIGNED", "DRIVER_ACCEPTED", "CANCELLED", "UNFULFILLED"],
    "SEARCHING_VEHICLES": ["VEHICLE_ASSIGNED", "DRIVER_ACCEPTED", "CANCELLED", "UNFULFILLED", "SUBMITTED"],
    "VEHICLE_ASSIGNED": ["DRIVER_ACCEPTED", "EN_ROUTE_TO_PICKUP", "SEARCHING_VEHICLES", "CANCELLED", "UNFULFILLED", "SUBMITTED"],
    "DRIVER_ACCEPTED": ["EN_ROUTE_TO_PICKUP", "SEARCHING_VEHICLES", "CANCELLED", "UNFULFILLED", "VEHICLE_ASSIGNED"],
    "EN_ROUTE_TO_PICKUP": ["ARRIVED_AT_PICKUP", "SEARCHING_VEHICLES", "CANCELLED", "UNFULFILLED"],
    "ARRIVED_AT_PICKUP": ["PATIENT_ONBOARD", "SEARCHING_VEHICLES", "CANCELLED", "UNFULFILLED"],
    "PATIENT_ONBOARD": ["EN_ROUTE_TO_DESTINATION", "COMPLETED", "CANCELLED", "SEARCHING_VEHICLES"],
    "EN_ROUTE_TO_DESTINATION": ["COMPLETED", "CANCELLED", "SEARCHING_VEHICLES"],
    "COMPLETED": [],
    "CANCELLED": ["SEARCHING_VEHICLES", "SUBMITTED"],
    "UNFULFILLED": ["SEARCHING_VEHICLES", "SUBMITTED"]
}


class EmergencyService:
    def create_request(
        self,
        db: Session,
        user: User,
        req_in: EmergencyRequestCreate,
        auto_allocate: bool = False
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

        # Automatically allocate nearest candidate ambulance if requested
        if auto_allocate:
            self.auto_allocate_emergency(db, emergency)

        return emergency

    def auto_allocate_emergency(self, db: Session, emergency: EmergencyRequest) -> Optional[VehicleAssignment]:
        """Runs the intelligent allocation engine and automatically assigns the best available vehicle."""
        from app.services.allocation.engine import allocation_engine
        from app.schemas.allocation import AssignmentCreate

        # Do not auto-allocate if emergency is already accepted, completed, or cancelled
        if emergency.current_status not in ["SUBMITTED", "SEARCHING_VEHICLES", "UNDER_REVIEW", "VEHICLE_ASSIGNED"]:
            return dispatch_repository.get_assignment_by_emergency_id(db, emergency.id)

        # If already actively assigned/accepted, return active assignment
        existing_active = db.query(VehicleAssignment).filter(
            VehicleAssignment.emergency_id == emergency.id,
            VehicleAssignment.status.in_(["PENDING", "ACCEPTED"])
        ).order_by(VehicleAssignment.id.desc()).first()
        if existing_active:
            return existing_active

        try:
            # Exclude drivers or vehicles that have previously rejected or cancelled this emergency
            past_rejected_driver_ids = set()
            past_rejected_vehicle_ids = set()
            for a in emergency.assignments:
                if a.status in ["REJECTED", "CANCELLED"]:
                    if a.driver_id:
                        past_rejected_driver_ids.add(a.driver_id)
                    if a.vehicle_id:
                        past_rejected_vehicle_ids.add(a.vehicle_id)

            eval_res = allocation_engine.evaluate_candidates_for_emergency(db, emergency)
            target_vehicle_id = None
            target_driver_id = None

            # 1. Check recommended vehicle
            if eval_res and eval_res.recommended_vehicle:
                rec = eval_res.recommended_vehicle
                if rec.vehicle_id not in past_rejected_vehicle_ids and rec.driver_id not in past_rejected_driver_ids:
                    target_vehicle_id = rec.vehicle_id
                    target_driver_id = rec.driver_id

            # 2. Check alternative candidates if recommended was previously rejected
            if not target_vehicle_id and eval_res and eval_res.alternatives:
                for alt in eval_res.alternatives:
                    if alt.vehicle_id not in past_rejected_vehicle_ids and alt.driver_id not in past_rejected_driver_ids:
                        target_vehicle_id = alt.vehicle_id
                        target_driver_id = alt.driver_id
                        break

            # 3. Fallback to any active available vehicle in fleet not previously rejected (or owned by rejecting driver)
            if not target_vehicle_id:
                avail_q = db.query(Vehicle).filter(
                    Vehicle.operational_status == "ACTIVE",
                    Vehicle.availability_status == "AVAILABLE"
                )
                if past_rejected_vehicle_ids:
                    avail_q = avail_q.filter(Vehicle.id.notin_(past_rejected_vehicle_ids))
                if past_rejected_driver_ids:
                    avail_q = avail_q.filter(
                        (Vehicle.current_driver_id.is_(None)) | (Vehicle.current_driver_id.notin_(past_rejected_driver_ids))
                    )
                avail_v = avail_q.first()
                if avail_v:
                    target_vehicle_id = avail_v.id
                    target_driver_id = avail_v.current_driver_id

            if target_vehicle_id:
                if not target_driver_id:
                    veh_obj = db.query(Vehicle).filter(Vehicle.id == target_vehicle_id).first()
                    if veh_obj and veh_obj.current_driver_id and veh_obj.current_driver_id not in past_rejected_driver_ids:
                        target_driver_id = veh_obj.current_driver_id
                    else:
                        d_query = db.query(Driver).filter(
                            Driver.is_active == True, 
                            Driver.is_on_duty == True,
                            Driver.id.notin_(past_rejected_driver_ids) if past_rejected_driver_ids else True
                        )
                        d_on_duty = d_query.first()
                        if not d_on_duty:
                            d_on_duty = db.query(Driver).filter(
                                Driver.is_active == True,
                                Driver.id.notin_(past_rejected_driver_ids) if past_rejected_driver_ids else True
                            ).first()
                        if d_on_duty:
                            target_driver_id = d_on_duty.id

                if target_driver_id and target_driver_id in past_rejected_driver_ids:
                    target_driver_id = None

                if target_vehicle_id:
                    assignment_in = AssignmentCreate(
                        emergency_id=emergency.id,
                        vehicle_id=target_vehicle_id,
                        driver_id=target_driver_id,
                        is_dispatcher_override=True,
                        override_reason="Automated Smart Dispatch Engine Allocation"
                    )
                    assignment = allocation_engine.assign_vehicle_to_emergency(
                        db=db,
                        assignment_in=assignment_in,
                        dispatcher_id=None
                    )
                    db.commit()
                    db.refresh(emergency)
                    logger.info(f"Auto-dispatch: assigned vehicle #{target_vehicle_id} to emergency #{emergency.id} ({emergency.tracking_code})")
                    return assignment
        except Exception as e:
            logger.warning(f"Auto-allocation attempt on emergency {emergency.id} failed: {e}")
            db.rollback()
        return None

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
            # Allow cancellation from any active status except completed
            if new_status == "CANCELLED" and old_status != "COMPLETED":
                pass
            # Allow returning to SEARCHING_VEHICLES (driver cancel/re-broadcast) from any active status except completed
            elif new_status == "SEARCHING_VEHICLES" and old_status != "COMPLETED":
                pass
            # Allow direct driver claiming from pre-dispatch states
            elif new_status in ["DRIVER_ACCEPTED", "VEHICLE_ASSIGNED"] and old_status in ["SUBMITTED", "UNDER_REVIEW", "SEARCHING_VEHICLES"]:
                pass
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Illegal state transition from '{old_status}' to '{new_status}'."
                )

        now = datetime.now(timezone.utc)
        emergency.current_status = new_status

        # Update specific milestone timestamps
        if new_status == "ARRIVED_AT_PICKUP" and not emergency.pickup_arrived_at:
            emergency.pickup_arrived_at = now
        elif new_status in ("COMPLETED", "SEARCHING_VEHICLES", "CANCELLED"):
            if new_status == "COMPLETED" and not emergency.completed_at:
                emergency.completed_at = now
                assign_target, trip_target = "COMPLETED", "COMPLETED"
            elif new_status == "SEARCHING_VEHICLES":
                assign_target, trip_target = "REJECTED", "CANCELLED"
            else:
                if not emergency.cancelled_at:
                    emergency.cancelled_at = now
                if notes:
                    emergency.cancellation_reason = notes
                assign_target, trip_target = "CANCELLED", "CANCELLED"

            open_assigns = db.query(VehicleAssignment).filter(
                VehicleAssignment.emergency_id == emergency.id,
                VehicleAssignment.status.in_(["PENDING", "ACCEPTED"])
            ).all()
            for a in open_assigns:
                a.status = assign_target
                if a.vehicle:
                    a.vehicle.availability_status = "AVAILABLE"
                if a.trip and a.trip.status not in ["COMPLETED", "CANCELLED"]:
                    a.trip.status = trip_target
                    if trip_target == "COMPLETED":
                        a.trip.completed_at = now

            open_trips = db.query(Trip).filter(
                Trip.emergency_id == emergency.id,
                Trip.status.notin_(["COMPLETED", "CANCELLED"])
            ).all()
            for t in open_trips:
                t.status = trip_target
                if trip_target == "COMPLETED":
                    t.completed_at = now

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
        user: Optional[User] = None,
        reason: str = "Requested by user"
    ) -> EmergencyRequest:
        emergency = db.query(EmergencyRequest).filter(
            EmergencyRequest.id == emergency_id
        ).first()

        if not emergency:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency request not found.")

        # If already cancelled, return directly without error
        if emergency.current_status == "CANCELLED":
            return emergency

        if emergency.current_status == "COMPLETED":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Emergency has already been completed."
            )

        return self.update_status(db, emergency_id, "CANCELLED", user=user, notes=f"Cancelled: {reason}")


emergency_service = EmergencyService()
