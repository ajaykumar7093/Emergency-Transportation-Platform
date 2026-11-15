from datetime import timedelta
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.core.config import settings
from app.core.security import verify_password, get_password_hash, create_access_token, decode_access_token
from app.models.user import User, Role, UserProfile
from app.models.provider import Provider
from app.repositories.user_repository import user_repository
from app.schemas.auth import RegisterRequest, Token
from app.core.logging import logger


class AuthService:
    def authenticate_user(self, db: Session, email: str, password: str) -> Optional[User]:
        user = user_repository.get_by_email(db, email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User account is inactive.")
        return user

    def register_user(self, db: Session, req: RegisterRequest) -> User:
        # Check if email exists
        if user_repository.get_by_email(db, req.email):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email is already registered.")
        
        # Check phone
        if user_repository.get_by_phone(db, req.phone_number):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Phone number is already registered.")

        # Create user
        new_user = User(
            email=req.email.strip().lower(),
            hashed_password=get_password_hash(req.password),
            full_name=req.full_name.strip(),
            phone_number=req.phone_number.strip(),
            is_active=True,
            is_verified=False
        )

        # Assign role
        target_role_name = req.role.strip().lower()
        if target_role_name not in ["user", "provider", "driver"]:
            target_role_name = "user"
        
        role = user_repository.get_role_by_name(db, target_role_name)
        if role:
            new_user.roles.append(role)
        else:
            default_role = user_repository.get_role_by_name(db, "user")
            if default_role:
                new_user.roles.append(default_role)

        db.add(new_user)
        db.flush()

        # If provider role, register pending provider organization
        if target_role_name == "provider" and req.organization_name:
            provider = Provider(
                user_id=new_user.id,
                organization_name=req.organization_name.strip(),
                license_number=req.license_number.strip() if req.license_number else f"LIC-TEMP-{new_user.id}",
                contact_email=new_user.email,
                contact_phone=new_user.phone_number,
                address=req.address.strip() if req.address else "Address pending",
                verification_status="PENDING",
                is_active=True
            )
            db.add(provider)
        else:
            # Create user profile
            profile = UserProfile(
                user_id=new_user.id,
                address=req.address.strip() if req.address else None
            )
            db.add(profile)

        db.commit()
        db.refresh(new_user)
        logger.info(f"New user registered: {new_user.email} (Role: {target_role_name})")
        return new_user

    def create_token_for_user(self, user: User) -> Token:
        roles = [r.name for r in user.roles]
        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "roles": roles,
            "full_name": user.full_name
        }
        expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(token_data, expires_delta=expires_delta)
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user_id=user.id,
            email=user.email,
            full_name=user.full_name,
            roles=roles
        )


auth_service = AuthService()
