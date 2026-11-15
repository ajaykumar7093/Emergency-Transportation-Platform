from typing import Optional, List
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_access_token
from app.core.config import settings
from app.repositories.user_repository import user_repository
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login", auto_error=False)


def extract_token_from_request(request: Request, token_header: Optional[str] = None) -> Optional[str]:
    # 1. Check Bearer token from header
    if token_header:
        return token_header
    
    # 2. Check Cookie
    cookie_token = request.cookies.get(settings.COOKIE_NAME)
    if cookie_token:
        # If stored with 'Bearer <token>' prefix or raw
        if cookie_token.startswith("Bearer "):
            return cookie_token[7:]
        return cookie_token
    
    # 3. Check query param for WebSockets or downloads
    query_token = request.query_params.get("token")
    if query_token:
        return query_token

    return None


def get_current_user(
    request: Request,
    token_header: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    token = extract_token_from_request(request, token_header)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please log in.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    payload = decode_access_token(token)
    if not payload or not payload.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired or invalid authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = int(payload["sub"])
    user = user_repository.get_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User associated with this token not found.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated.",
        )
    
    return user


def get_optional_current_user(
    request: Request,
    token_header: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Optional[User]:
    try:
        return get_current_user(request, token_header, db)
    except HTTPException:
        return None


def require_role(role_name: str):
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if not current_user.has_role(role_name) and not current_user.has_role("admin"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied: requires '{role_name}' privilege.",
            )
        return current_user
    return role_checker


def require_any_role(role_names: List[str]):
    def roles_checker(current_user: User = Depends(get_current_user)) -> User:
        user_roles = current_user.role_names
        if "admin" in user_roles:
            return current_user
        if not any(r in user_roles for r in role_names):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied: requires one of {role_names} privileges.",
            )
        return current_user
    return roles_checker
