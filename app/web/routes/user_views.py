from fastapi import APIRouter, Depends, Request, Form, status, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import generate_csrf_token, verify_csrf_token
from app.web.dependencies import require_web_user
from app.repositories.emergency_repository import emergency_repository
from app.services.emergency.emergency_service import emergency_service
from app.schemas.emergency import EmergencyRequestCreate
from app.models.emergency import EmergencyRequest, EmergencyCategory, EmergencyPriority
from app.models.feedback import Feedback
from app.models.user import User

templates = Jinja2Templates(directory="templates")
router = APIRouter()


@router.get("/dashboard", response_class=HTMLResponse)
def user_dashboard(
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    my_requests = emergency_repository.get_by_user(db, current_user.id)
    active_requests = [r for r in my_requests if r.current_status not in ["COMPLETED", "CANCELLED", "UNFULFILLED"]]
    history_requests = [r for r in my_requests if r.current_status in ["COMPLETED", "CANCELLED", "UNFULFILLED"]]

    return templates.TemplateResponse(
        request=request,
        name="dashboards/user_dashboard.html",
        context={
            "current_user": current_user,
            "active_requests": active_requests,
            "history_requests": history_requests
        }
    )


@router.get("/emergency/new", response_class=HTMLResponse)
def new_emergency_page(
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    categories = emergency_repository.get_all_categories(db)
    priorities = emergency_repository.get_all_priorities(db)
    csrf_token = generate_csrf_token(f"user_{current_user.id}")

    return templates.TemplateResponse(
        request=request,
        name="emergencies/request_form.html",
        context={
            "current_user": current_user,
            "categories": categories,
            "priorities": priorities,
            "csrf_token": csrf_token,
            "error": None
        }
    )


@router.post("/emergency/new", response_class=HTMLResponse)
def new_emergency_post(
    request: Request,
    category_id: int = Form(...),
    priority_id: int = Form(None),
    caller_name: str = Form(...),
    caller_phone: str = Form(...),
    patient_name: str = Form(None),
    patient_age: int = Form(None),
    patient_gender: str = Form(None),
    patient_condition: str = Form(None),
    passenger_count: int = Form(1),
    pickup_address: str = Form(...),
    pickup_latitude: float = Form(...),
    pickup_longitude: float = Form(...),
    destination_address: str = Form(None),
    destination_latitude: float = Form(None),
    destination_longitude: float = Form(None),
    description: str = Form(None),
    csrf_token: str = Form(...),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    if not verify_csrf_token(csrf_token):
        categories = emergency_repository.get_all_categories(db)
        priorities = emergency_repository.get_all_priorities(db)
        return templates.TemplateResponse(
            request=request,
            name="emergencies/request_form.html",
            context={
                "current_user": current_user,
                "categories": categories,
                "priorities": priorities,
                "csrf_token": generate_csrf_token(f"user_{current_user.id}"),
                "error": "Session validation failed. Please try again."
            },
            status_code=400
        )

    try:
        req_in = EmergencyRequestCreate(
            category_id=category_id,
            priority_id=priority_id,
            caller_name=caller_name,
            caller_phone=caller_phone,
            patient_name=patient_name,
            patient_age=patient_age,
            patient_gender=patient_gender,
            patient_condition=patient_condition,
            passenger_count=passenger_count,
            pickup_address=pickup_address,
            pickup_latitude=pickup_latitude,
            pickup_longitude=pickup_longitude,
            destination_address=destination_address,
            destination_latitude=destination_latitude,
            destination_longitude=destination_longitude,
            description=description
        )
        emergency = emergency_service.create_request(db, current_user, req_in)
        return RedirectResponse(f"/emergency/tracking/{emergency.tracking_code}", status_code=status.HTTP_303_SEE_OTHER)
    except Exception as e:
        detail = getattr(e, "detail", str(e))
        categories = emergency_repository.get_all_categories(db)
        priorities = emergency_repository.get_all_priorities(db)
        return templates.TemplateResponse(
            request=request,
            name="emergencies/request_form.html",
            context={
                "current_user": current_user,
                "categories": categories,
                "priorities": priorities,
                "csrf_token": generate_csrf_token(f"user_{current_user.id}"),
                "error": detail
            },
            status_code=400
        )


@router.get("/emergency/tracking/{tracking_code}", response_class=HTMLResponse)
def tracking_view(
    tracking_code: str,
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    emergency = emergency_repository.get_by_tracking_code(db, tracking_code)
    if not emergency:
        raise HTTPException(status_code=404, detail="Emergency record not found.")

    # Permissions
    if emergency.user_id != current_user.id and not (current_user.has_role("admin") or current_user.has_role("dispatcher")):
        raise HTTPException(status_code=403, detail="Access denied.")

    active_assignment = emergency.active_assignment
    return templates.TemplateResponse(
        request=request,
        name="emergencies/user_tracking.html",
        context={
            "current_user": current_user,
            "emergency": emergency,
            "assignment": active_assignment
        }
    )


@router.post("/emergency/tracking/{tracking_code}/cancel")
def cancel_emergency_view(
    tracking_code: str,
    reason: str = Form(...),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    emergency = emergency_repository.get_by_tracking_code(db, tracking_code)
    if not emergency:
        raise HTTPException(status_code=404, detail="Emergency not found.")

    emergency_service.cancel_request(db, emergency.id, current_user, reason)
    return RedirectResponse(f"/emergency/tracking/{tracking_code}", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/emergency/{tracking_code}/feedback", response_class=HTMLResponse)
def feedback_page(
    tracking_code: str,
    request: Request,
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    emergency = emergency_repository.get_by_tracking_code(db, tracking_code)
    if not emergency:
        raise HTTPException(status_code=404, detail="Emergency record not found.")

    return templates.TemplateResponse(
        request=request,
        name="emergencies/feedback_form.html",
        context={
            "current_user": current_user,
            "emergency": emergency,
            "error": None
        }
    )


@router.post("/emergency/{tracking_code}/feedback")
def submit_feedback(
    tracking_code: str,
    rating_overall: int = Form(...),
    rating_response_time: int = Form(5),
    rating_staff_professionalism: int = Form(5),
    comments: str = Form(None),
    current_user: User = Depends(require_web_user),
    db: Session = Depends(get_db)
):
    emergency = emergency_repository.get_by_tracking_code(db, tracking_code)
    if not emergency or emergency.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Emergency record not found.")

    feedback = Feedback(
        emergency_id=emergency.id,
        user_id=current_user.id,
        rating_overall=rating_overall,
        rating_response_time=rating_response_time,
        rating_staff_professionalism=rating_staff_professionalism,
        comments=comments
    )
    db.add(feedback)
    db.commit()
    return RedirectResponse("/dashboard", status_code=status.HTTP_303_SEE_OTHER)
