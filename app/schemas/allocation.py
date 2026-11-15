from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class CandidateEvaluation(BaseModel):
    vehicle_id: int
    registration_number: str
    make: str
    model: str
    vehicle_type_code: str
    vehicle_type_name: str
    provider_id: int
    provider_name: str
    driver_id: Optional[int] = None
    driver_name: Optional[str] = None
    driver_phone: Optional[str] = None
    distance_km: float
    estimated_travel_time_minutes: float
    time_score: float
    capability_score: float
    availability_score: float
    capacity_score: float
    geo_score: float
    final_score: float
    is_eligible: bool
    ineligibility_reasons: List[str] = []
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location_age_seconds: Optional[int] = None
    is_location_stale: bool = False


class AllocationRecommendationResponse(BaseModel):
    emergency_id: int
    tracking_code: str
    emergency_priority: str
    emergency_category: str
    recommended_vehicle: Optional[CandidateEvaluation] = None
    alternatives: List[CandidateEvaluation] = []
    explanation: str
    weights_used: Dict[str, float]
    generated_at: datetime


class AssignmentCreate(BaseModel):
    emergency_id: int
    vehicle_id: int
    driver_id: Optional[int] = None
    is_dispatcher_override: bool = False
    override_reason: Optional[str] = None


class AssignmentResponse(BaseModel):
    id: int
    emergency_id: int
    vehicle_id: int
    driver_id: Optional[int] = None
    dispatcher_id: Optional[int] = None
    status: str
    assigned_at: datetime
    accepted_at: Optional[datetime] = None
    rejected_at: Optional[datetime] = None
    is_dispatcher_override: bool
    override_reason: Optional[str] = None
    allocation_score: Optional[float] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
