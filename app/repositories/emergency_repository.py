from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.repositories.base import BaseRepository
from app.models.emergency import (
    EmergencyRequest,
    EmergencyCategory,
    EmergencyPriority,
    EmergencyStatusHistory
)


class EmergencyRepository(BaseRepository[EmergencyRequest]):
    def __init__(self):
        super().__init__(EmergencyRequest)

    def get_by_tracking_code(self, db: Session, code: str) -> Optional[EmergencyRequest]:
        return db.query(EmergencyRequest).filter(EmergencyRequest.tracking_code == code.strip().upper()).first()

    def get_by_user(self, db: Session, user_id: int) -> List[EmergencyRequest]:
        return db.query(EmergencyRequest).filter(
            EmergencyRequest.user_id == user_id
        ).order_by(desc(EmergencyRequest.requested_at)).all()

    def get_active_emergencies(self, db: Session) -> List[EmergencyRequest]:
        active_statuses = [
            "SUBMITTED", "UNDER_REVIEW", "SEARCHING_VEHICLES",
            "VEHICLE_ASSIGNED", "DRIVER_ACCEPTED", "EN_ROUTE_TO_PICKUP",
            "ARRIVED_AT_PICKUP", "PATIENT_ONBOARD", "EN_ROUTE_TO_DESTINATION"
        ]
        return db.query(EmergencyRequest).filter(
            EmergencyRequest.current_status.in_(active_statuses)
        ).order_by(EmergencyRequest.requested_at).all()

    def get_all_categories(self, db: Session) -> List[EmergencyCategory]:
        return db.query(EmergencyCategory).filter(EmergencyCategory.is_active == True).all()

    def get_category_by_id(self, db: Session, id: int) -> Optional[EmergencyCategory]:
        return db.query(EmergencyCategory).filter(EmergencyCategory.id == id).first()

    def get_category_by_code(self, db: Session, code: str) -> Optional[EmergencyCategory]:
        return db.query(EmergencyCategory).filter(EmergencyCategory.code == code).first()

    def get_all_priorities(self, db: Session) -> List[EmergencyPriority]:
        return db.query(EmergencyPriority).order_by(EmergencyPriority.level).all()

    def get_priority_by_id(self, db: Session, id: int) -> Optional[EmergencyPriority]:
        return db.query(EmergencyPriority).filter(EmergencyPriority.id == id).first()

    def get_priority_by_code(self, db: Session, code: str) -> Optional[EmergencyPriority]:
        return db.query(EmergencyPriority).filter(EmergencyPriority.code == code).first()

    def log_status_history(
        self,
        db: Session,
        emergency_id: int,
        from_status: Optional[str],
        to_status: str,
        user_id: Optional[int] = None,
        notes: Optional[str] = None
    ) -> EmergencyStatusHistory:
        hist = EmergencyStatusHistory(
            emergency_id=emergency_id,
            from_status=from_status,
            to_status=to_status,
            changed_by_user_id=user_id,
            notes=notes
        )
        db.add(hist)
        db.commit()
        db.refresh(hist)
        return hist


emergency_repository = EmergencyRepository()
