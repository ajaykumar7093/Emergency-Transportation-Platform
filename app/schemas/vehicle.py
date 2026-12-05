from typing import Optional, List
from datetime import datetime, date
from pydantic import BaseModel, Field, ConfigDict


class VehicleCapabilityResponse(BaseModel):
    id: int
    code: str
    name: str
    category: str
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class VehicleTypeResponse(BaseModel):
    id: int
    code: str
    name: str
    description: Optional[str] = None
    minimum_staff: int
    capabilities: List[VehicleCapabilityResponse] = []

    model_config = ConfigDict(from_attributes=True)


class VehicleLocationCreate(BaseModel):
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    speed: Optional[float] = Field(0.0, ge=0.0, le=250.0)
    heading: Optional[float] = Field(0.0, ge=0.0, le=360.0)
    accuracy: Optional[float] = Field(0.0, ge=0.0)
    vehicle_id: Optional[int] = None


class VehicleLocationResponse(BaseModel):
    id: int
    vehicle_id: int
    driver_id: Optional[int] = None
    latitude: float
    longitude: float
    speed: Optional[float] = 0.0
    heading: Optional[float] = 0.0
    accuracy: Optional[float] = 0.0
    recorded_at: datetime
    is_stale: bool

    model_config = ConfigDict(from_attributes=True)


class VehicleCreate(BaseModel):
    registration_number: str = Field(..., min_length=3, max_length=50)
    vin: Optional[str] = None
    make: str = Field(..., min_length=2, max_length=100)
    model: str = Field(..., min_length=1, max_length=100)
    year: Optional[int] = Field(2024, ge=1990, le=2030)
    vehicle_type_id: int
    passenger_capacity: int = Field(1, ge=1, le=20)
    capability_ids: List[int] = []
    current_driver_id: Optional[int] = None


class VehicleUpdate(BaseModel):
    make: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    passenger_capacity: Optional[int] = None
    operational_status: Optional[str] = None  # ACTIVE, MAINTENANCE, DECOMMISSIONED
    availability_status: Optional[str] = None  # AVAILABLE, ASSIGNED, EN_ROUTE, OFFLINE
    current_driver_id: Optional[int] = None
    capability_ids: Optional[List[int]] = None


class VehicleResponse(BaseModel):
    id: int
    provider_id: int
    current_driver_id: Optional[int] = None
    registration_number: str
    vin: Optional[str] = None
    make: str
    model: str
    year: int
    passenger_capacity: int
    operational_status: str
    availability_status: str
    approval_status: str
    is_active: bool
    vehicle_type: VehicleTypeResponse
    capabilities: List[VehicleCapabilityResponse] = []
    latest_location: Optional[VehicleLocationResponse] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
