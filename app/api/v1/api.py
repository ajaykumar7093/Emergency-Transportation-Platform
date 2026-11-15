from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth,
    emergencies,
    vehicles,
    allocations,
    tracking,
    providers,
    drivers,
    analytics
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(emergencies.router, prefix="/emergencies", tags=["Emergencies"])
api_router.include_router(vehicles.router, prefix="/vehicles", tags=["Vehicles"])
api_router.include_router(allocations.router, prefix="/allocations", tags=["Allocations"])
api_router.include_router(tracking.router, prefix="/tracking", tags=["Tracking"])
api_router.include_router(providers.router, prefix="/providers", tags=["Providers"])
api_router.include_router(drivers.router, prefix="/drivers", tags=["Drivers"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
