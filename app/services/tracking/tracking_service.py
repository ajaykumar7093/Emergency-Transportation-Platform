from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.core.config import settings
from app.core.logging import logger
from app.utils.geo import is_valid_coordinate, is_location_stale, haversine_distance_km
from app.models.vehicle import Vehicle, VehicleLocation
from app.models.provider import Driver
from app.models.dispatch import VehicleAssignment, Trip
from app.models.user import User
from app.schemas.tracking import LocationUpdate, LiveVehicleTracking


class TrackingService:
    def __init__(self):
        # In-memory latest coordinate cache for microsecond reads
        self._latest_positions: Dict[int, Dict[str, Any]] = {}

    def ingest_location(
        self,
        db: Session,
        user: User,
        loc_in: LocationUpdate
    ) -> LiveVehicleTracking:
        # Validate coordinates
        if not is_valid_coordinate(loc_in.latitude, loc_in.longitude):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid latitude ({loc_in.latitude}) or longitude ({loc_in.longitude}) value."
            )

        # Validate velocity
        if loc_in.speed and loc_in.speed > settings.SPEED_MAX_KMH:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unrealistic ground speed detected: {loc_in.speed} km/h (Limit: {settings.SPEED_MAX_KMH} km/h)."
            )

        # Find driver record for user
        driver = db.query(Driver).filter(Driver.user_id == user.id).first()
        driver_id = driver.id if driver else None

        # Resolve vehicle
        vehicle = None
        if loc_in.vehicle_id:
            vehicle = db.query(Vehicle).filter(Vehicle.id == loc_in.vehicle_id).first()
        elif driver:
            # Check vehicle driven by this driver
            vehicle = db.query(Vehicle).filter(Vehicle.current_driver_id == driver.id).first()
            if not vehicle:
                # Check active assignment for this driver
                active_assign = db.query(VehicleAssignment).filter(
                    VehicleAssignment.driver_id == driver.id,
                    VehicleAssignment.status.in_(["PENDING", "ACCEPTED"])
                ).first()
                if active_assign:
                    vehicle = active_assign.vehicle

        if not vehicle:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No vehicle found associated with this driver session."
            )

        now = datetime.now(timezone.utc)

        # Store in vehicle_locations table
        location_record = VehicleLocation(
            vehicle_id=vehicle.id,
            driver_id=driver_id,
            latitude=loc_in.latitude,
            longitude=loc_in.longitude,
            speed=loc_in.speed or 0.0,
            heading=loc_in.heading or 0.0,
            accuracy=loc_in.accuracy or 0.0,
            recorded_at=now,
            is_stale=False
        )
        db.add(location_record)

        # Check if vehicle has an active trip and update distance if available
        active_trip = db.query(Trip).filter(
            Trip.vehicle_id == vehicle.id,
            Trip.status.in_(["EN_ROUTE_TO_PICKUP", "ARRIVED_AT_PICKUP", "PATIENT_ONBOARD", "EN_ROUTE_TO_DESTINATION"])
        ).first()

        trip_status = active_trip.status if active_trip else None
        emergency_id = active_trip.emergency_id if active_trip else None

        db.commit()

        # Update cache
        self._latest_positions[vehicle.id] = {
            "latitude": loc_in.latitude,
            "longitude": loc_in.longitude,
            "speed": loc_in.speed or 0.0,
            "heading": loc_in.heading or 0.0,
            "accuracy": loc_in.accuracy or 0.0,
            "recorded_at": now,
            "is_stale": False,
            "driver_name": user.full_name,
            "trip_status": trip_status,
            "emergency_id": emergency_id
        }

        return LiveVehicleTracking(
            vehicle_id=vehicle.id,
            registration_number=vehicle.registration_number,
            vehicle_type=vehicle.vehicle_type.code,
            latitude=loc_in.latitude,
            longitude=loc_in.longitude,
            speed=loc_in.speed or 0.0,
            heading=loc_in.heading or 0.0,
            accuracy=loc_in.accuracy or 0.0,
            recorded_at=now,
            is_stale=False,
            driver_name=user.full_name,
            trip_status=trip_status,
            emergency_id=emergency_id
        )

    def get_vehicle_tracking(self, db: Session, vehicle_id: int) -> Optional[LiveVehicleTracking]:
        vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
        if not vehicle:
            return None

        latest_loc = vehicle.latest_location
        if not latest_loc:
            return None

        is_stale, _ = is_location_stale(latest_loc.recorded_at)
        
        # Check active assignment/trip
        active_assign = db.query(VehicleAssignment).filter(
            VehicleAssignment.vehicle_id == vehicle.id,
            VehicleAssignment.status.in_(["PENDING", "ACCEPTED"])
        ).first()

        trip_status = active_assign.trip.status if (active_assign and active_assign.trip) else None
        emergency_id = active_assign.emergency_id if active_assign else None

        return LiveVehicleTracking(
            vehicle_id=vehicle.id,
            registration_number=vehicle.registration_number,
            vehicle_type=vehicle.vehicle_type.code,
            latitude=latest_loc.latitude,
            longitude=latest_loc.longitude,
            speed=latest_loc.speed or 0.0,
            heading=latest_loc.heading or 0.0,
            accuracy=latest_loc.accuracy or 0.0,
            recorded_at=latest_loc.recorded_at,
            is_stale=is_stale,
            driver_name=vehicle.current_driver.user.full_name if (vehicle.current_driver and vehicle.current_driver.user) else None,
            trip_status=trip_status,
            emergency_id=emergency_id
        )


tracking_service = TrackingService()
