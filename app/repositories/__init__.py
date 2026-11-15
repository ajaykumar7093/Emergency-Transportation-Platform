from app.repositories.base import BaseRepository
from app.repositories.user_repository import user_repository, UserRepository
from app.repositories.vehicle_repository import vehicle_repository, VehicleRepository
from app.repositories.emergency_repository import emergency_repository, EmergencyRepository
from app.repositories.dispatch_repository import dispatch_repository, DispatchRepository
from app.repositories.analytics_repository import analytics_repository, AnalyticsRepository

__all__ = [
    "BaseRepository",
    "user_repository",
    "UserRepository",
    "vehicle_repository",
    "VehicleRepository",
    "emergency_repository",
    "EmergencyRepository",
    "dispatch_repository",
    "DispatchRepository",
    "analytics_repository",
    "AnalyticsRepository"
]
