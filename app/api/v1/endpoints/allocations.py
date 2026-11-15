from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.permissions import get_current_user, require_any_role
from app.schemas.allocation import (
    AllocationRecommendationResponse,
    AssignmentCreate,
    AssignmentResponse
)
from app.services.allocation.engine import allocation_engine
from app.repositories.emergency_repository import emergency_repository
from app.models.user import User
from app.websocket.connection_manager import ws_manager

router = APIRouter()


@router.get("/{emergency_id}/recommendations", response_model=AllocationRecommendationResponse)
def get_recommendations(
    emergency_id: int,
    current_user: User = Depends(require_any_role(["admin", "dispatcher"])),
    db: Session = Depends(get_db)
):
    emergency = emergency_repository.get_by_id(db, emergency_id)
    if not emergency:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency request not found.")
    
    return allocation_engine.evaluate_candidates_for_emergency(db, emergency)


@router.post("/assign", response_model=AssignmentResponse)
async def assign_vehicle(
    assignment_in: AssignmentCreate,
    current_user: User = Depends(require_any_role(["admin", "dispatcher"])),
    db: Session = Depends(get_db)
):
    assignment = allocation_engine.assign_vehicle_to_emergency(
        db=db,
        assignment_in=assignment_in,
        dispatcher_id=current_user.id
    )

    # Broadcast to room and dispatchers
    await ws_manager.broadcast_to_room(f"tracking_{assignment.emergency_id}", {
        "type": "VEHICLE_ASSIGNED",
        "data": {
            "emergency_id": assignment.emergency_id,
            "vehicle_id": assignment.vehicle_id,
            "vehicle_plate": assignment.vehicle.registration_number,
            "driver_name": assignment.driver.user.full_name if (assignment.driver and assignment.driver.user) else "Assigned"
        }
    })

    await ws_manager.broadcast_dispatch("VEHICLE_ASSIGNED", {
        "emergency_id": assignment.emergency_id,
        "vehicle_id": assignment.vehicle_id,
        "dispatcher_name": current_user.full_name
    })

    return assignment
