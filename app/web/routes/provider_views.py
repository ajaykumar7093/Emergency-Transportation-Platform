from fastapi import APIRouter, Depends, Request, Form, status, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.database import get_db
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
            "error": None
        }
    )


@router.post("/provider/vehicles")
def register_provider_vehicle(
    request: Request,
    registration_number: str = Form(...),
    make: str = Form(...),
    model: str = Form(...),
    year: int = Form(...),
    vehicle_type_id: int = Form(...),
    passenger_capacity: int = Form(1),
    vin: str = Form(None),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    try:
        veh_in = VehicleCreate(
            registration_number=registration_number,
            make=make,
            model=model,
            year=year,
            vehicle_type_id=vehicle_type_id,
            passenger_capacity=passenger_capacity,
            vin=vin
        )
        vehicle_service.register_vehicle(db, current_user, veh_in)
        return RedirectResponse("/provider/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    except Exception as e:
        detail = getattr(e, "detail", str(e))
        provider = db.query(Provider).filter(Provider.user_id == current_user.id).first()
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
                "error": detail
            },
            status_code=400
        )
