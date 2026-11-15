from app.core.database import Base
from app.models.user import User, Role, UserProfile, user_roles
from app.models.provider import Provider, Driver
from app.models.vehicle import (
    Vehicle,
    VehicleType,
    VehicleCapability,
    VehicleDocument,
    VehicleLocation,
    vehicle_capability_associations,
    vehicle_type_capabilities
)
from app.models.emergency import (
    EmergencyRequest,
    EmergencyCategory,
    EmergencyPriority,
    EmergencyStatusHistory
)
from app.models.dispatch import (
    VehicleAssignment,
    Trip,
    TripStatusHistory
)
from app.models.notification import Notification
from app.models.feedback import Feedback
from app.models.audit import AuditLog
from app.models.settings import SystemSetting

__all__ = [
    "Base",
    "User",
    "Role",
    "UserProfile",
    "user_roles",
    "Provider",
    "Driver",
    "Vehicle",
    "VehicleType",
    "VehicleCapability",
    "VehicleDocument",
    "VehicleLocation",
    "vehicle_capability_associations",
    "vehicle_type_capabilities",
    "EmergencyRequest",
    "EmergencyCategory",
    "EmergencyPriority",
    "EmergencyStatusHistory",
    "VehicleAssignment",
    "Trip",
    "TripStatusHistory",
    "Notification",
    "Feedback",
    "AuditLog",
    "SystemSetting"
]
