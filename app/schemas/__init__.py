from app.schemas.auth import Token, TokenPayload, LoginRequest, RegisterRequest
from app.schemas.user import UserResponse, UserProfileUpdate, UserProfileResponse, RoleResponse
from app.schemas.vehicle import (
    VehicleCreate,
    VehicleUpdate,
    VehicleResponse,
    VehicleTypeResponse,
    VehicleCapabilityResponse,
    VehicleLocationCreate,
    VehicleLocationResponse
)
from app.schemas.emergency import (
    EmergencyRequestCreate,
    EmergencyRequestResponse,
    EmergencyStatusUpdate,
    EmergencyCancel,
    EmergencyCategoryResponse,
    EmergencyPriorityResponse,
    EmergencyStatusHistoryResponse
)
from app.schemas.allocation import (
    CandidateEvaluation,
    AllocationRecommendationResponse,
    AssignmentCreate,
    AssignmentResponse
)
from app.schemas.tracking import LocationUpdate, LiveVehicleTracking
from app.schemas.analytics import OverviewMetrics, AnalyticsOverviewResponse

__all__ = [
    "Token",
    "TokenPayload",
    "LoginRequest",
    "RegisterRequest",
    "UserResponse",
    "UserProfileUpdate",
    "UserProfileResponse",
    "RoleResponse",
    "VehicleCreate",
    "VehicleUpdate",
    "VehicleResponse",
    "VehicleTypeResponse",
    "VehicleCapabilityResponse",
    "VehicleLocationCreate",
    "VehicleLocationResponse",
    "EmergencyRequestCreate",
    "EmergencyRequestResponse",
    "EmergencyStatusUpdate",
    "EmergencyCancel",
    "EmergencyCategoryResponse",
    "EmergencyPriorityResponse",
    "EmergencyStatusHistoryResponse",
    "CandidateEvaluation",
    "AllocationRecommendationResponse",
    "AssignmentCreate",
    "AssignmentResponse",
    "LocationUpdate",
    "LiveVehicleTracking",
    "OverviewMetrics",
    "AnalyticsOverviewResponse"
]
