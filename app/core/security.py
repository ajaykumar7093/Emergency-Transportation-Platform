from datetime import datetime, timedelta, timezone
from typing import Optional, Any, Dict
import secrets
import hmac
import hashlib
import jwt
from passlib.context import CryptContext
from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        return False


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire, "iat": datetime.now(timezone.utc)})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except jwt.PyJWTError:
        return None


def generate_tracking_code() -> str:
    """Generates unique human-readable tracking code: EMG-YYYYMMDD-XXXX"""
    date_str = datetime.now().strftime("%Y%m%d")
    random_str = secrets.token_hex(2).upper()
    return f"EMG-{date_str}-{random_str}"


def generate_csrf_token(session_id: str = "guest") -> str:
    """Generates a secure HMAC-based CSRF token"""
    timestamp = str(int(datetime.now(timezone.utc).timestamp()))
    message = f"{session_id}:{timestamp}"
    signature = hmac.new(
        settings.CSRF_SECRET.encode(),
        message.encode(),
        hashlib.sha256
    ).hexdigest()
    return f"{message}:{signature}"


def verify_csrf_token(token: str, max_age_seconds: int = 86400) -> bool:
    """Verifies HMAC signature and expiration of CSRF token"""
    if not token or ":" not in token:
        return False
    parts = token.split(":")
    if len(parts) != 3:
        return False
    
    session_id, timestamp_str, signature = parts
    try:
        timestamp = int(timestamp_str)
        now = int(datetime.now(timezone.utc).timestamp())
        if now - timestamp > max_age_seconds:
            return False
        
        expected_message = f"{session_id}:{timestamp_str}"
        expected_sig = hmac.new(
            settings.CSRF_SECRET.encode(),
            expected_message.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(signature, expected_sig)
    except Exception:
        return False
