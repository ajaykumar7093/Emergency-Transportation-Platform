from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.repositories.base import BaseRepository
from app.models.vehicle import (
    Vehicle,
    VehicleType,
    VehicleCapability,
    VehicleLocation,
    VehicleDocument
)
from app.models.dispatch import VehicleAssignment


class VehicleRepository(BaseRepository[Vehicle]):
    def __init__(self):
        super().__init__(Vehicle)

    def get_by_registration(self, db: Session, reg_number: str) -> Optional[Vehicle]:
        return db.query(Vehicle).filter(Vehicle.registration_number == reg_number.strip().upper()).first()

    def get_by_provider(self, db: Session, provider_id: int) -> List[Vehicle]:
        return db.query(Vehicle).filter(Vehicle.provider_id == provider_id).all()

    def get_all_active(self, db: Session) -> List[Vehicle]:
        return db.query(Vehicle).filter(
            Vehicle.is_active == True,
            Vehicle.approval_status == "APPROVED"
        ).all()

    def get_available_candidates(self, db: Session) -> List[Vehicle]:
        """
        Retrieves active, approved, and currently available vehicles that are not in an active assignment.
        """
        active_assignment_statuses = [
            "PENDING", "ACCEPTED", "EN_ROUTE_TO_PICKUP",
            "ARRIVED_AT_PICKUP", "PATIENT_ONBOARD", "EN_ROUTE_TO_DESTINATION"
        ]
        
        # Subquery for vehicles currently assigned
        subq = db.query(VehicleAssignment.vehicle_id).filter(
            VehicleAssignment.status.in_(active_assignment_statuses)
        ).subquery()

        return db.query(Vehicle).filter(
            Vehicle.is_active == True,
            Vehicle.approval_status == "APPROVED",
            Vehicle.operational_status == "ACTIVE",
            Vehicle.availability_status == "AVAILABLE",
            ~Vehicle.id.in_(subq)
        ).all()

    def get_vehicle_type_by_code(self, db: Session, code: str) -> Optional[VehicleType]:
        return db.query(VehicleType).filter(VehicleType.code == code).first()

    def get_all_vehicle_types(self, db: Session) -> List[VehicleType]:
        return db.query(VehicleType).all()

    def get_all_capabilities(self, db: Session) -> List[VehicleCapability]:
        return db.query(VehicleCapability).all()

    def record_location(
        self,
        db: Session,
        vehicle_id: int,
        latitude: float,
        longitude: float,
        speed: float = 0.0,
        heading: float = 0.0,
        accuracy: float = 0.0,
        driver_id: Optional[int] = None
    ) -> VehicleLocation:
        loc = VehicleLocation(
            vehicle_id=vehicle_id,
            driver_id=driver_id,
            latitude=latitude,
            longitude=longitude,
            speed=speed,
            heading=heading,
            accuracy=accuracy,
            is_stale=False
        )
        db.add(loc)
        db.commit()
        db.refresh(loc)
        return loc


vehicle_repository = VehicleRepository()
