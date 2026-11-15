from typing import Optional, List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.vehicle import Vehicle, VehicleType, VehicleCapability, VehicleDocument
from app.models.provider import Provider, Driver
from app.models.user import User
from app.repositories.vehicle_repository import vehicle_repository
from app.schemas.vehicle import VehicleCreate, VehicleUpdate
from app.core.logging import logger


class VehicleService:
    def register_vehicle(
        self,
        db: Session,
        user: User,
        veh_in: VehicleCreate
    ) -> Vehicle:
        # Resolve provider
        provider = None
        if user.has_role("provider"):
            provider = db.query(Provider).filter(Provider.user_id == user.id).first()
        elif user.has_role("admin") or user.has_role("dispatcher"):
            # Provider explicitly specified or fallback to first approved provider
            provider = db.query(Provider).filter(Provider.verification_status == "APPROVED").first()

        if not provider:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Active provider organization required to register vehicles."
            )

        # Check existing registration plate
        existing = vehicle_repository.get_by_registration(db, veh_in.registration_number)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Vehicle registration plate '{veh_in.registration_number}' is already registered."
            )

        # Validate vehicle type
        vtype = db.query(VehicleType).filter(VehicleType.id == veh_in.vehicle_type_id).first()
        if not vtype:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle type not found.")

        vehicle = Vehicle(
            provider_id=provider.id,
            registration_number=veh_in.registration_number.strip().upper(),
            vin=veh_in.vin.strip().upper() if veh_in.vin else None,
            make=veh_in.make.strip(),
            model=veh_in.model.strip(),
            year=veh_in.year,
            vehicle_type_id=vtype.id,
            passenger_capacity=veh_in.passenger_capacity,
            operational_status="ACTIVE",
            availability_status="AVAILABLE",
            approval_status="APPROVED" if user.has_role("admin") else "PENDING",
            is_active=True,
            current_driver_id=veh_in.current_driver_id
        )

        # Attach capabilities
        if veh_in.capability_ids:
            caps = db.query(VehicleCapability).filter(VehicleCapability.id.in_(veh_in.capability_ids)).all()
            vehicle.capabilities.extend(caps)
        else:
            # Default to the capabilities inherent to the vehicle type
            vehicle.capabilities.extend(vtype.capabilities)

        db.add(vehicle)
        db.commit()
        db.refresh(vehicle)
        logger.info(f"Registered new vehicle: {vehicle.registration_number} ({vtype.code})")
        return vehicle

    def update_vehicle_status(
        self,
        db: Session,
        vehicle_id: int,
        operational_status: Optional[str] = None,
        availability_status: Optional[str] = None
    ) -> Vehicle:
        vehicle = vehicle_repository.get_by_id(db, vehicle_id)
        if not vehicle:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found.")

        if operational_status:
            if operational_status not in ["ACTIVE", "MAINTENANCE", "DECOMMISSIONED"]:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid operational status.")
            vehicle.operational_status = operational_status

        if availability_status:
            if availability_status not in ["AVAILABLE", "ASSIGNED", "EN_ROUTE", "OFFLINE"]:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid availability status.")
            vehicle.availability_status = availability_status

        db.commit()
        db.refresh(vehicle)
        return vehicle

    def set_driver_duty_status(
        self,
        db: Session,
        user: User,
        is_on_duty: bool
    ) -> Driver:
        driver = db.query(Driver).filter(Driver.user_id == user.id).first()
        if not driver:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Driver record not found for user.")

        driver.is_on_duty = is_on_duty
        db.commit()
        db.refresh(driver)
        logger.info(f"Driver #{driver.id} ({user.full_name}) duty status set to {is_on_duty}")
        return driver


vehicle_service = VehicleService()
