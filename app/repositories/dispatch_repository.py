from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.repositories.base import BaseRepository
from app.models.dispatch import VehicleAssignment, Trip, TripStatusHistory


class DispatchRepository(BaseRepository[VehicleAssignment]):
    def __init__(self):
        super().__init__(VehicleAssignment)

    def get_active_assignment_for_vehicle(self, db: Session, vehicle_id: int) -> Optional[VehicleAssignment]:
        active_statuses = ["PENDING", "ACCEPTED"]
        return db.query(VehicleAssignment).filter(
            VehicleAssignment.vehicle_id == vehicle_id,
            VehicleAssignment.status.in_(active_statuses)
        ).first()

    def get_assignment_by_emergency_id(self, db: Session, emergency_id: int) -> Optional[VehicleAssignment]:
        return db.query(VehicleAssignment).filter(
            VehicleAssignment.emergency_id == emergency_id
        ).order_by(desc(VehicleAssignment.assigned_at)).first()

    def get_driver_active_assignment(self, db: Session, driver_id: int) -> Optional[VehicleAssignment]:
        active_statuses = ["PENDING", "ACCEPTED"]
        return db.query(VehicleAssignment).filter(
            VehicleAssignment.driver_id == driver_id,
            VehicleAssignment.status.in_(active_statuses)
        ).first()

    def get_trip_by_assignment_id(self, db: Session, assignment_id: int) -> Optional[Trip]:
        return db.query(Trip).filter(Trip.assignment_id == assignment_id).first()

    def get_trip_by_emergency_id(self, db: Session, emergency_id: int) -> Optional[Trip]:
        return db.query(Trip).filter(Trip.emergency_id == emergency_id).first()

    def create_trip(self, db: Session, trip_data: dict) -> Trip:
        trip = Trip(**trip_data)
        db.add(trip)
        db.commit()
        db.refresh(trip)
        return trip

    def log_trip_status(
        self,
        db: Session,
        trip_id: int,
        from_status: Optional[str],
        to_status: str,
        driver_id: Optional[int] = None,
        notes: Optional[str] = None
    ) -> TripStatusHistory:
        hist = TripStatusHistory(
            trip_id=trip_id,
            from_status=from_status,
            to_status=to_status,
            driver_id=driver_id,
            notes=notes
        )
        db.add(hist)
        db.commit()
        db.refresh(hist)
        return hist


dispatch_repository = DispatchRepository()
