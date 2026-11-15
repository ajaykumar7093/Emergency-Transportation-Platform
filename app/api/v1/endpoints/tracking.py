from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.permissions import get_current_user, require_role
from app.schemas.tracking import LocationUpdate, LiveVehicleTracking
from app.services.tracking.tracking_service import tracking_service
from app.models.user import User
from app.websocket.connection_manager import ws_manager

router = APIRouter()


@router.post("/location", response_model=LiveVehicleTracking)
async def submit_driver_location(
    loc_in: LocationUpdate,
    current_user: User = Depends(require_role("driver")),
    db: Session = Depends(get_db)
):
    live_tracking = tracking_service.ingest_location(db, current_user, loc_in)

    # Broadcast location to tracking room if on active emergency
    if live_tracking.emergency_id:
        await ws_manager.broadcast_tracking(live_tracking.emergency_id, live_tracking.model_dump())

    # Also broadcast to central dispatch map
    await ws_manager.broadcast_dispatch("VEHICLE_MOVED", live_tracking.model_dump())

    return live_tracking


@router.get("/vehicles/{vehicle_id}", response_model=LiveVehicleTracking)
def get_vehicle_location(
    vehicle_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    tracking = tracking_service.get_vehicle_tracking(db, vehicle_id)
    if not tracking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No GPS location telemetry found for vehicle."
        )
    return tracking
