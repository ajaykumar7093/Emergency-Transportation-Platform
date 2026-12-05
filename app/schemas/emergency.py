from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, model_validator


class EmergencyPriorityResponse(BaseModel):
    id: int
    code: str
    name: str
    level: int
    max_response_time_minutes: int
    color_hex: str
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class EmergencyCategoryResponse(BaseModel):
    id: int
    code: str
    name: str
    default_priority_id: int
    required_vehicle_type_id: Optional[int] = None
    description: Optional[str] = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class EmergencyRequestCreate(BaseModel):
    category_id: int
    priority_id: Optional[int] = None
    description: Optional[str] = None
    caller_name: str = Field(..., min_length=2, max_length=150)
    caller_phone: str = Field(..., min_length=7, max_length=30)
    patient_name: Optional[str] = None
    patient_age: Optional[int] = Field(None, ge=0, le=130)
    patient_gender: Optional[str] = None
    patient_condition: Optional[str] = None
    passenger_count: int = Field(1, ge=1, le=10)
    pickup_address: str = Field(..., min_length=3, max_length=255)
    pickup_latitude: float = Field(..., ge=-90.0, le=90.0)
    pickup_longitude: float = Field(..., ge=-180.0, le=180.0)
    destination_address: Optional[str] = None
    destination_latitude: Optional[float] = Field(None, ge=-90.0, le=90.0)
    destination_longitude: Optional[float] = Field(None, ge=-180.0, le=180.0)


class EmergencyStatusUpdate(BaseModel):
    new_status: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def reconcile_status(cls, data):
        if isinstance(data, dict):
            if "status" in data and not data.get("new_status"):
                data["new_status"] = data["status"]
            elif "new_status" in data and not data.get("status"):
                data["status"] = data["new_status"]
        return data


class EmergencyCancel(BaseModel):
    reason: str = Field(..., min_length=3, max_length=500)


class EmergencyStatusHistoryResponse(BaseModel):
    id: int
    emergency_id: int
    from_status: Optional[str] = None
    to_status: str
    changed_by_user_id: Optional[int] = None
    notes: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EmergencyRequestResponse(BaseModel):
    id: int
    tracking_code: str
    user_id: int
    category_id: int
    priority_id: int
    description: Optional[str] = None
    caller_name: str
    caller_phone: str
    patient_name: Optional[str] = None
    patient_age: Optional[int] = None
    patient_gender: Optional[str] = None
    patient_condition: Optional[str] = None
    passenger_count: int
    pickup_address: str
    pickup_latitude: float
    pickup_longitude: float
    destination_address: Optional[str] = None
    destination_latitude: Optional[float] = None
    destination_longitude: Optional[float] = None
    current_status: str
    requested_at: datetime
    assigned_at: Optional[datetime] = None
    pickup_arrived_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    cancellation_reason: Optional[str] = None
    category: Optional[EmergencyCategoryResponse] = None
    priority: Optional[EmergencyPriorityResponse] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
