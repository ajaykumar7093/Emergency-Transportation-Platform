from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.database import get_db, engine
from app.web.dependencies import require_web_user
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.audit import AuditLog
from app.repositories.analytics_repository import analytics_repository
from app.services.allocation.routing import routing_service
from app.services.notifications.adapters import email_adapter, sms_adapter

templates = Jinja2Templates(directory="templates")
router = APIRouter()


@router.get("/admin/analytics", response_class=HTMLResponse)
@router.get("/admin/reports", response_class=HTMLResponse)
def admin_analytics_view(
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    if not (current_user.has_role("admin") or current_user.has_role("dispatcher")):
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)

    analytics_data = analytics_repository.get_overview_report(db)
    return templates.TemplateResponse(
        request=request,
        name="analytics/overview.html",
        context={
            "current_user": current_user,
            "analytics": analytics_data
        }
    )


@router.get("/admin/fleet", response_class=HTMLResponse)
@router.get("/admin/vehicles", response_class=HTMLResponse)
def admin_fleet_view(
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    if not (current_user.has_role("admin") or current_user.has_role("dispatcher")):
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)

    vehicles = db.query(Vehicle).all()
    return templates.TemplateResponse(
        request=request,
        name="vehicles/admin_list.html",
        context={
            "current_user": current_user,
            "vehicles": vehicles
        }
    )


@router.get("/admin/drivers")
def admin_drivers_redirect():
    return RedirectResponse("/dispatch", status_code=status.HTTP_302_FOUND)


@router.get("/admin/audit-logs", response_class=HTMLResponse)
@router.get("/admin/audit", response_class=HTMLResponse)
def admin_audit_logs_view(
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    if not current_user.has_role("admin"):
        return RedirectResponse("/dispatch", status_code=status.HTTP_302_FOUND)

    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(100).all()
    return templates.TemplateResponse(
        request=request,
        name="admin/audit_logs.html",
        context={
            "current_user": current_user,
            "logs": logs
        }
    )


@router.get("/admin/integrations", response_class=HTMLResponse)
@router.get("/admin/settings", response_class=HTMLResponse)
def admin_integrations_view(
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    if not current_user.has_role("admin"):
        return RedirectResponse("/dispatch", status_code=status.HTTP_302_FOUND)

    # Live checks
    db_dialect = engine.dialect.name
    postgis_available = False
    try:
        if db_dialect == "postgresql":
            res = db.execute(text("SELECT PostGIS_Version();")).scalar()
            postgis_available = bool(res)
    except Exception:
        postgis_available = False

    integrations = {
        "database": {
            "name": "Database & Geospatial Engine",
            "status": "ONLINE",
            "detail": f"Active: {db_dialect.upper()}" + (" (PostGIS active)" if postgis_available else " (Fallback/Haversine)"),
            "configured": True
        },
        "routing": routing_service.get_integration_status(),
        "email": email_adapter.get_status(),
        "sms": sms_adapter.get_status()
    }

    return templates.TemplateResponse(
        request=request,
        name="admin/settings.html",
        context={
            "current_user": current_user,
            "integrations": integrations
        }
    )
