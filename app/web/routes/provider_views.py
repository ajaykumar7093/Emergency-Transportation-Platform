from typing import Optional
from fastapi import APIRouter, Depends, Request, Form, status, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import generate_csrf_token
from app.web.dependencies import require_web_user
from app.models.provider import Provider, Driver
from app.models.vehicle import Vehicle, VehicleType, VehicleCapability
from app.models.user import User
from app.services.vehicle.vehicle_service import vehicle_service
from app.schemas.vehicle import VehicleCreate

templates = Jinja2Templates(directory="templates")
router = APIRouter()


@router.get("/provider/dashboard", response_class=HTMLResponse)
def provider_dashboard(
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    provider = db.query(Provider).filter(Provider.user_id == current_user.id).first()
    if not provider and not current_user.has_role("admin"):
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)

    if not provider and current_user.has_role("admin"):
        provider = db.query(Provider).first()

    vehicles = db.query(Vehicle).filter(Vehicle.provider_id == provider.id).all() if provider else []
    drivers = db.query(Driver).filter(Driver.provider_id == provider.id).all() if provider else []
    vehicle_types = db.query(VehicleType).all()
    capabilities = db.query(VehicleCapability).all()
    csrf_token = generate_csrf_token(f"user_{current_user.id}")

    return templates.TemplateResponse(
        request=request,
        name="dashboards/provider_dashboard.html",
        context={
            "current_user": current_user,
            "provider": provider,
            "vehicles": vehicles,
            "drivers": drivers,
            "vehicle_types": vehicle_types,
            "capabilities": capabilities,
            "csrf_token": csrf_token,
            "error": None
        }
    )


@router.get("/provider/vehicles")
@router.get("/provider/fleet")
def provider_fleet_get_redirect():
    return RedirectResponse("/provider/dashboard", status_code=status.HTTP_302_FOUND)


@router.post("/provider/vehicles")
def register_provider_vehicle(
    request: Request,
    registration_number: Optional[str] = Form(None),
    make: Optional[str] = Form(None),
    model: Optional[str] = Form(None),
    year: Optional[int] = Form(2024),
    vehicle_type_id: Optional[int] = Form(None),
    passenger_capacity: Optional[int] = Form(None),
    capacity: Optional[int] = Form(None),
    vin: Optional[str] = Form(None),
    base_station_name: Optional[str] = Form(None),
    csrf_token: Optional[str] = Form(None),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    provider = db.query(Provider).filter(Provider.user_id == current_user.id).first()
    if not provider and current_user.has_role("admin"):
        provider = db.query(Provider).first()

    def _render_error(error_msg: str):
        vehicles = db.query(Vehicle).filter(Vehicle.provider_id == provider.id).all() if provider else []
        drivers = db.query(Driver).filter(Driver.provider_id == provider.id).all() if provider else []
        return templates.TemplateResponse(
            request=request,
            name="dashboards/provider_dashboard.html",
            context={
                "current_user": current_user,
                "provider": provider,
                "vehicles": vehicles,
                "drivers": drivers,
                "vehicle_types": db.query(VehicleType).all(),
                "capabilities": db.query(VehicleCapability).all(),
                "csrf_token": generate_csrf_token(f"user_{current_user.id}"),
                "error": error_msg
            },
            status_code=400
        )

    if not registration_number or not registration_number.strip():
        return _render_error("Vehicle registration plate number is required.")
    if not make or not make.strip():
        return _render_error("Vehicle make (manufacturer) is required.")
    if not model or not model.strip():
        return _render_error("Vehicle model is required.")

    if not vehicle_type_id:
        vtype = db.query(VehicleType).first()
        vehicle_type_id = vtype.id if vtype else 1

    try:
        actual_year = int(year) if year else 2024
        actual_capacity = int(passenger_capacity or capacity or 2)
        veh_in = VehicleCreate(
            registration_number=registration_number.strip().upper(),
            make=make.strip(),
            model=model.strip(),
            year=actual_year,
            vehicle_type_id=int(vehicle_type_id),
            passenger_capacity=actual_capacity,
            vin=vin.strip() if vin else None
        )
        vehicle_service.register_vehicle(db, current_user, veh_in)
        return RedirectResponse("/provider/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    except Exception as e:
        detail = getattr(e, "detail", str(e))
        return _render_error(detail)
