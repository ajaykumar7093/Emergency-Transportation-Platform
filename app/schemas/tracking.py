from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class LocationUpdate(BaseModel):
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    speed: Optional[float] = Field(0.0, ge=0.0, le=250.0)
    heading: Optional[float] = Field(0.0, ge=0.0, le=360.0)
    accuracy: Optional[float] = Field(0.0, ge=0.0)
    vehicle_id: Optional[int] = None


class LiveVehicleTracking(BaseModel):
    vehicle_id: int
    registration_number: str
    vehicle_type: str
    latitude: float
    longitude: float
    speed: float
    heading: float
    accuracy: float
    recorded_at: datetime
    is_stale: bool
    driver_name: Optional[str] = None
    trip_status: Optional[str] = None
    emergency_id: Optional[int] = None
