from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.permissions import get_current_user, require_any_role
from app.schemas.emergency import (
    EmergencyRequestCreate,
    EmergencyRequestResponse,
    EmergencyStatusUpdate,
    EmergencyCancel,
    EmergencyCategoryResponse,
    EmergencyPriorityResponse,
    EmergencyStatusHistoryResponse
)
from app.services.emergency.emergency_service import emergency_service
from app.repositories.emergency_repository import emergency_repository
from app.models.user import User
from app.models.emergency import EmergencyRequest
from app.websocket.connection_manager import ws_manager

router = APIRouter()


@router.get("/categories", response_model=List[EmergencyCategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    return emergency_repository.get_all_categories(db)


@router.get("/priorities", response_model=List[EmergencyPriorityResponse])
def get_priorities(db: Session = Depends(get_db)):
    return emergency_repository.get_all_priorities(db)


@router.post("", response_model=EmergencyRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_emergency(
    req_in: EmergencyRequestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    emergency = emergency_service.create_request(db, current_user, req_in)
    
    # Broadcast to dispatch room via WebSocket
    await ws_manager.broadcast_dispatch("NEW_EMERGENCY", {
        "emergency_id": emergency.id,
        "tracking_code": emergency.tracking_code,
        "category": emergency.category.name if emergency.category else "",
        "priority": emergency.priority.code if emergency.priority else "",
        "caller_name": emergency.caller_name,
        "pickup_address": emergency.pickup_address,
        "latitude": emergency.pickup_latitude,
        "longitude": emergency.pickup_longitude,
        "requested_at": emergency.requested_at.isoformat()
    })
    
    return emergency


@router.get("", response_model=List[EmergencyRequestResponse])
def list_emergencies(
    status_filter: Optional[str] = Query(None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # If standard user, only view own requests
    if current_user.has_role("user") and not (current_user.has_role("admin") or current_user.has_role("dispatcher")):
        return emergency_repository.get_by_user(db, current_user.id)
    
    # Privileged: dispatchers and admins view all
    query = db.query(EmergencyRequest)
    if status_filter:
        query = query.filter(EmergencyRequest.current_status == status_filter)
    return query.order_by(EmergencyRequest.requested_at.desc()).all()


@router.get("/{emergency_id}", response_model=EmergencyRequestResponse)
def get_emergency(
    emergency_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    emergency = emergency_repository.get_by_id(db, emergency_id)
    if not emergency:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency not found.")
    
    # Permissions check
    if current_user.has_role("user") and not (current_user.has_role("admin") or current_user.has_role("dispatcher")):
        if emergency.user_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    return emergency


@router.patch("/{emergency_id}/status", response_model=EmergencyRequestResponse)
async def update_emergency_status(
    emergency_id: int,
    status_in: EmergencyStatusUpdate,
    current_user: User = Depends(require_any_role(["admin", "dispatcher", "driver"])),
    db: Session = Depends(get_db)
):
    target_status = status_in.new_status or status_in.status
    if not target_status:
        raise HTTPException(status_code=400, detail="Status must be provided")
    emergency = emergency_service.update_status(
        db, emergency_id, target_status, user=current_user, notes=status_in.notes
    )

    # Broadcast update
    await ws_manager.broadcast_dispatch("EMERGENCY_STATUS_UPDATED", {
        "emergency_id": emergency.id,
        "tracking_code": emergency.tracking_code,
        "new_status": emergency.current_status
    })

    return emergency


@router.post("/{emergency_id}/cancel", response_model=EmergencyRequestResponse)
async def cancel_emergency(
    emergency_id: str,
    cancel_in: EmergencyCancel,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    emg = None
    if str(emergency_id).isdigit():
        emg = emergency_repository.get_by_id(db, int(emergency_id))
    if not emg:
        emg = emergency_repository.get_by_tracking_code(db, str(emergency_id).strip().upper())
    if not emg:
        raise HTTPException(status_code=404, detail="Emergency not found")

    emergency = emergency_service.cancel_request(db, emg.id, current_user, cancel_in.reason)
    
    await ws_manager.broadcast_dispatch("EMERGENCY_CANCELLED", {
        "emergency_id": emergency.id,
        "tracking_code": emergency.tracking_code,
        "reason": cancel_in.reason
    })

    return emergency
