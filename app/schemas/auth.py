from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user_id: int
    email: str
    full_name: str
    roles: List[str]


class TokenPayload(BaseModel):
    sub: Optional[str] = None
    email: Optional[str] = None
    roles: List[str] = []
    exp: Optional[int] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: str = Field(..., min_length=2, max_length=150)
    phone_number: str = Field(..., min_length=7, max_length=20)
    role: str = "user"  # user, provider, driver
    # Optional provider fields
    organization_name: Optional[str] = None
    license_number: Optional[str] = None
    address: Optional[str] = None
