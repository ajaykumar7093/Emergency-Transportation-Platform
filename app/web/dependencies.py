from typing import Optional
from fastapi import Request, HTTPException, status, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.permissions import get_current_user, get_optional_current_user
from app.models.user import User


def get_web_user(
    request: Request,
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Retrieves authenticated user from session cookie for Jinja2 web views without raising HTTP 401."""
    return get_optional_current_user(request, None, db)


def require_web_user(
    request: Request,
    db: Session = Depends(get_db)
) -> User:
    """Ensures user is logged in for protected HTML views; raises 401 which error handler redirects to /login."""
    user = get_optional_current_user(request, None, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Login required")
    return user
