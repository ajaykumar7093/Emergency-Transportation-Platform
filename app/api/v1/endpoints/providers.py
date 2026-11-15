from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.permissions import get_current_user, require_role, require_any_role
from app.models.provider import Provider, Driver
from app.models.user import User

router = APIRouter()


@router.get("")
def list_providers(
    current_user: User = Depends(require_any_role(["admin", "dispatcher"])),
    db: Session = Depends(get_db)
):
    providers = db.query(Provider).all()
    return [
        {
            "id": p.id,
            "organization_name": p.organization_name,
            "license_number": p.license_number,
            "contact_email": p.contact_email,
            "contact_phone": p.contact_phone,
            "verification_status": p.verification_status,
            "is_active": p.is_active,
            "vehicle_count": len(p.vehicles),
            "driver_count": len(p.drivers)
        }
        for p in providers
    ]


@router.patch("/{provider_id}/status")
def update_provider_status(
    provider_id: int,
    verification_status: str,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    provider = db.query(Provider).filter(Provider.id == provider_id).first()
    if not provider:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Provider not found.")
    
    if verification_status not in ["APPROVED", "REJECTED", "PENDING"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid verification status.")

    provider.verification_status = verification_status
    db.commit()
    return {"message": f"Provider verification status updated to {verification_status}"}
