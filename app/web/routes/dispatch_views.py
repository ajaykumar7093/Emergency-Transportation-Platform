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

    return templates.TemplateResponse(
        request=request,
        name="dashboards/admin_dashboard.html",
        context={
            "current_user": current_user,
            "metrics": metrics,
            "active_emergencies": active_emergencies,
            "vehicles": vehicles
        }
    )


@router.get("/dispatch/emergencies/{emergency_id}", response_class=HTMLResponse)
def dispatch_emergency_detail(
    emergency_id: int,
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    if not (current_user.has_role("admin") or current_user.has_role("dispatcher")):
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)

    emergency = emergency_repository.get_by_id(db, emergency_id)
    if not emergency:
        raise HTTPException(status_code=404, detail="Emergency not found")

    # Run allocation engine for candidate evaluation
    recommendations = allocation_engine.evaluate_candidates_for_emergency(db, emergency)
    all_available_vehicles = vehicle_repository.get_available_candidates(db)

    return templates.TemplateResponse(
        request=request,
        name="emergencies/admin_detail.html",
        context={
            "current_user": current_user,
            "emergency": emergency,
            "recommendations": recommendations,
            "all_available_vehicles": all_available_vehicles
        }
    )


@router.post("/dispatch/emergencies/{emergency_id}/assign")
def assign_vehicle_post(
    emergency_id: int,
    request: Request,
    vehicle_id: int = Form(...),
    is_override: bool = Form(False),
    override_reason: str = Form(None),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    if not (current_user.has_role("admin") or current_user.has_role("dispatcher")):
        raise HTTPException(status_code=403, detail="Forbidden")

    try:
        assignment_in = AssignmentCreate(
            emergency_id=emergency_id,
            vehicle_id=vehicle_id,
            is_dispatcher_override=is_override,
            override_reason=override_reason
        )
        allocation_engine.assign_vehicle_to_emergency(
            db=db,
            assignment_in=assignment_in,
            dispatcher_id=current_user.id
        )
        return RedirectResponse(f"/dispatch/emergencies/{emergency_id}", status_code=status.HTTP_303_SEE_OTHER)
    except Exception as e:
        detail = getattr(e, "detail", str(e))
        emergency = emergency_repository.get_by_id(db, emergency_id)
        recommendations = allocation_engine.evaluate_candidates_for_emergency(db, emergency)
        all_available_vehicles = vehicle_repository.get_available_candidates(db)
        return templates.TemplateResponse(
            request=request,
            name="emergencies/admin_detail.html",
            context={
                "current_user": current_user,
                "emergency": emergency,
                "recommendations": recommendations,
                "all_available_vehicles": all_available_vehicles,
                "error": detail
            },
            status_code=400
        )
