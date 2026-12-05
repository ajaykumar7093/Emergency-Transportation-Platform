from typing import Optional, Any
from fastapi import APIRouter, Depends, Request, Form, status, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.permissions import require_any_role
from app.web.dependencies import require_web_user
from app.repositories.emergency_repository import emergency_repository
from app.repositories.vehicle_repository import vehicle_repository
from app.repositories.analytics_repository import analytics_repository
from app.services.allocation.engine import allocation_engine
from app.schemas.allocation import AssignmentCreate
from app.models.emergency import EmergencyRequest
from app.models.vehicle import Vehicle
from app.models.provider import Driver
from app.models.user import User

templates = Jinja2Templates(directory="templates")
router = APIRouter()


@router.get("/dispatch", response_class=HTMLResponse)
def dispatch_dashboard(
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    if not (current_user.has_role("admin") or current_user.has_role("dispatcher")):
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)

    metrics = analytics_repository.get_overview_metrics(db)
    active_emergencies = emergency_repository.get_active_emergencies(db)
    vehicles = vehicle_repository.get_all(db, limit=50)
    drivers = db.query(Driver).filter(Driver.is_active == True).all()

    return templates.TemplateResponse(
        request=request,
        name="dashboards/admin_dashboard.html",
        context={
            "current_user": current_user,
            "metrics": metrics,
            "active_emergencies": active_emergencies,
            "vehicles": vehicles,
            "drivers": drivers
        }
    )


def _find_emergency(db: Session, ident: str):
    ident_str = str(ident).strip()
    if ident_str.isdigit():
        emg = emergency_repository.get_by_id(db, int(ident_str))
        if emg:
            return emg
    return emergency_repository.get_by_tracking_code(db, ident_str)


@router.get("/dispatch/emergencies/{emergency_id}", response_class=HTMLResponse)
def dispatch_emergency_detail(
    emergency_id: str,
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    if not (current_user.has_role("admin") or current_user.has_role("dispatcher")):
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)

    emergency = _find_emergency(db, emergency_id)
    if not emergency:
        return RedirectResponse("/dispatch", status_code=status.HTTP_302_FOUND)

    # Run allocation engine for candidate evaluation
    recommendations = allocation_engine.evaluate_candidates_for_emergency(db, emergency)
    all_available_vehicles = vehicle_repository.get_available_candidates(db)
    drivers = db.query(Driver).filter(Driver.is_active == True).all()

    return templates.TemplateResponse(
        request=request,
        name="emergencies/admin_detail.html",
        context={
            "current_user": current_user,
            "emergency": emergency,
            "recommendations": recommendations,
            "all_available_vehicles": all_available_vehicles,
            "drivers": drivers
        }
    )


@router.post("/dispatch/emergencies/{emergency_id}/assign")
def assign_vehicle_post(
    emergency_id: str,
    request: Request,
    vehicle_id: int = Form(...),
    driver_id: Optional[str] = Form(None),
    is_override: Any = Form(False),
    override_reason: Optional[str] = Form(None),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    if not (current_user.has_role("admin") or current_user.has_role("dispatcher")):
        raise HTTPException(status_code=403, detail="Forbidden")

    emergency = _find_emergency(db, emergency_id)
    if not emergency:
        return RedirectResponse("/dispatch", status_code=status.HTTP_302_FOUND)

    is_override_bool = str(is_override).lower() in ["true", "1", "yes", "on"]
    actual_driver_id = None
    if driver_id and str(driver_id).strip() and str(driver_id).strip() not in ["None", "null", ""]:
        try:
            actual_driver_id = int(driver_id)
        except (ValueError, TypeError):
            actual_driver_id = None

    try:
        assignment_in = AssignmentCreate(
            emergency_id=emergency.id,
            vehicle_id=vehicle_id,
            driver_id=actual_driver_id,
            is_dispatcher_override=is_override_bool,
            override_reason=override_reason
        )
        allocation_engine.assign_vehicle_to_emergency(
            db=db,
            assignment_in=assignment_in,
            dispatcher_id=current_user.id
        )
        return RedirectResponse(f"/dispatch/emergencies/{emergency.id}", status_code=status.HTTP_303_SEE_OTHER)
    except Exception as e:
        detail = getattr(e, "detail", str(e))
        recommendations = allocation_engine.evaluate_candidates_for_emergency(db, emergency)
        all_available_vehicles = vehicle_repository.get_available_candidates(db)
        drivers = db.query(Driver).filter(Driver.is_active == True).all()
        return templates.TemplateResponse(
            request=request,
            name="emergencies/admin_detail.html",
            context={
                "current_user": current_user,
                "emergency": emergency,
                "recommendations": recommendations,
                "all_available_vehicles": all_available_vehicles,
                "drivers": drivers,
                "error": detail
            },
            status_code=400
        )
