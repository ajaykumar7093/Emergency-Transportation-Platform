from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, Body
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.permissions import get_current_user, require_any_role
from app.schemas.vehicle import (
    VehicleCreate,
    VehicleUpdate,
    VehicleResponse,
    VehicleTypeResponse,
    VehicleCapabilityResponse
)
from app.services.vehicle.vehicle_service import vehicle_service
from app.repositories.vehicle_repository import vehicle_repository
from app.models.user import User
from app.models.vehicle import Vehicle, VehicleType, VehicleCapability
from app.models.provider import Provider

router = APIRouter()


@router.get("/types", response_model=List[VehicleTypeResponse])
def get_vehicle_types(db: Session = Depends(get_db)):
    return vehicle_repository.get_all_vehicle_types(db)


@router.get("/capabilities", response_model=List[VehicleCapabilityResponse])
def get_capabilities(db: Session = Depends(get_db)):
    return vehicle_repository.get_all_capabilities(db)


@router.post("", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
def create_vehicle(
    veh_in: VehicleCreate,
    current_user: User = Depends(require_any_role(["admin", "provider"])),
    db: Session = Depends(get_db)
):
    vehicle = vehicle_service.register_vehicle(db, current_user, veh_in)
    return vehicle


@router.get("", response_model=List[VehicleResponse])
def list_vehicles(
    operational_status: Optional[str] = None,
    availability_status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Vehicle).filter(Vehicle.is_active == True)
    
    # If provider, only view own vehicles
    if current_user.has_role("provider") and not (current_user.has_role("admin") or current_user.has_role("dispatcher")):
        provider = db.query(Provider).filter(Provider.user_id == current_user.id).first()
        if provider:
            query = query.filter(Vehicle.provider_id == provider.id)
        else:
            return []

    if operational_status:
        query = query.filter(Vehicle.operational_status == operational_status)
    if availability_status:
        query = query.filter(Vehicle.availability_status == availability_status)
        
    return query.all()


@router.get("/{vehicle_id}", response_model=VehicleResponse)
def get_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    vehicle = vehicle_repository.get_by_id(db, vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found.")
    return vehicle


@router.patch("/{vehicle_id}/availability", response_model=VehicleResponse)
def update_availability(
    vehicle_id: int,
    availability_status: Optional[str] = Query(None),
    status_update: Optional[dict] = Body(None),
    current_user: User = Depends(require_any_role(["admin", "dispatcher", "provider", "driver"])),
    db: Session = Depends(get_db)
):
    target_status = availability_status
    if not target_status and status_update and isinstance(status_update, dict):
        target_status = status_update.get("availability_status") or status_update.get("status")
    if not target_status:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="availability_status is required")
    return vehicle_service.update_vehicle_status(db, vehicle_id, availability_status=target_status)
