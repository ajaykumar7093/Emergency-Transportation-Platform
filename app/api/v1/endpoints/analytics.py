from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.database import get_db, engine
from app.core.permissions import require_any_role
from app.schemas.analytics import AnalyticsOverviewResponse
from app.services.analytics.analytics_service import analytics_service
from app.services.allocation.routing import routing_service
from app.services.notifications.adapters import email_adapter, sms_adapter
from app.models.user import User

router = APIRouter()


@router.get("/overview", response_model=AnalyticsOverviewResponse)
def get_analytics_overview(
    current_user: User = Depends(require_any_role(["admin", "dispatcher"])),
    db: Session = Depends(get_db)
):
    return analytics_service.get_dashboard_analytics(db)


@router.get("/export/csv")
def export_csv(
    current_user: User = Depends(require_any_role(["admin", "dispatcher", "provider"])),
    db: Session = Depends(get_db)
):
    csv_content = analytics_service.export_emergencies_csv(db)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=emergency_records.csv"}
    )


@router.get("/integrations")
def get_system_integrations_status(
    current_user: User = Depends(require_any_role(["admin", "dispatcher"])),
    db: Session = Depends(get_db)
):
    # Check Database & PostGIS
    db_dialect = engine.dialect.name
    postgis_available = False
    try:
        if db_dialect == "postgresql":
            res = db.execute(text("SELECT PostGIS_Version();")).scalar()
            postgis_available = bool(res)
    except Exception:
        postgis_available = False

    db_status = {
        "name": "Database & Geospatial Engine",
        "dialect": db_dialect,
        "status": "ONLINE",
        "postgis_enabled": postgis_available,
        "detail": f"Active engine: {db_dialect.upper()}" + (" (PostGIS enabled)" if postgis_available else " (Standard Haversine)")
    }

    # Check Routing
    routing_status = routing_service.get_integration_status()

    # Check Email
    email_status = email_adapter.get_status()

    # Check SMS
    sms_status = sms_adapter.get_status()

    return {
        "database": db_status,
        "routing": routing_status,
        "email": email_status,
        "sms": sms_status
    }
