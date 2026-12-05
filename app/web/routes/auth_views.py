from fastapi import APIRouter, Depends, Request, Form, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.core.security import generate_csrf_token, verify_csrf_token
from app.services.authentication.auth_service import auth_service
from app.schemas.auth import RegisterRequest
from app.web.dependencies import get_web_user

templates = Jinja2Templates(directory="templates")
router = APIRouter()


@router.get("/login", response_class=HTMLResponse)
@router.get("/signin", response_class=HTMLResponse)
@router.get("/sign-in", response_class=HTMLResponse)
def login_page(request: Request, user=Depends(get_web_user)):
    if user:
        if user.has_role("admin") or user.has_role("dispatcher"):
            return RedirectResponse("/dispatch", status_code=status.HTTP_302_FOUND)
        elif user.has_role("provider"):
            return RedirectResponse("/provider/dashboard", status_code=status.HTTP_302_FOUND)
        elif user.has_role("driver"):
            return RedirectResponse("/driver/dashboard", status_code=status.HTTP_302_FOUND)
        else:
            return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)

    csrf_token = generate_csrf_token("auth")
    return templates.TemplateResponse(
        request=request,
        name="auth/login.html",
        context={
            "csrf_token": csrf_token,
            "error": None,
            "current_user": None
        }
    )


@router.post("/login", response_class=HTMLResponse)
@router.post("/signin", response_class=HTMLResponse)
@router.post("/sign-in", response_class=HTMLResponse)
def login_post(
    request: Request,
    response: Response,
    email: str = Form(...),
    password: str = Form(...),
    csrf_token: str = Form(...),
    db: Session = Depends(get_db)
):
    if not verify_csrf_token(csrf_token):
        return templates.TemplateResponse(
            request=request,
            name="auth/login.html",
            context={
                "csrf_token": generate_csrf_token("auth"),
                "error": "Invalid or expired session security token. Please try again.",
                "current_user": None
            },
            status_code=400
        )

    user = auth_service.authenticate_user(db, email, password)
    if not user:
        return templates.TemplateResponse(
            request=request,
            name="auth/login.html",
            context={
                "csrf_token": generate_csrf_token("auth"),
                "error": "Invalid email or password. Please verify credentials.",
                "current_user": None
            },
            status_code=401
        )

    token = auth_service.create_token_for_user(user)
    
    # Target URL based on primary role
    if user.has_role("admin") or user.has_role("dispatcher"):
        redirect_url = "/dispatch"
    elif user.has_role("provider"):
        redirect_url = "/provider/dashboard"
    elif user.has_role("driver"):
        redirect_url = "/driver/dashboard"
    else:
        redirect_url = "/dashboard"

    res = RedirectResponse(redirect_url, status_code=status.HTTP_303_SEE_OTHER)
    res.set_cookie(
        key=settings.COOKIE_NAME,
        value=token.access_token,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        httponly=True,
        samesite="lax",
        secure=False
    )
    return res


@router.get("/register", response_class=HTMLResponse)
@router.get("/signup", response_class=HTMLResponse)
@router.get("/sign-up", response_class=HTMLResponse)
def register_page(request: Request, user=Depends(get_web_user)):
    if user:
        return RedirectResponse("/dashboard", status_code=status.HTTP_302_FOUND)
    csrf_token = generate_csrf_token("auth")
    return templates.TemplateResponse(
        request=request,
        name="auth/register.html",
        context={
            "csrf_token": csrf_token,
            "error": None,
            "current_user": None
        }
    )


@router.post("/register", response_class=HTMLResponse)
@router.post("/signup", response_class=HTMLResponse)
@router.post("/sign-up", response_class=HTMLResponse)
def register_post(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    full_name: str = Form(...),
    phone_number: str = Form(...),
    role: str = Form("user"),
    organization_name: str = Form(None),
    license_number: str = Form(None),
    address: str = Form(None),
    csrf_token: str = Form(...),
    db: Session = Depends(get_db)
):
    if not verify_csrf_token(csrf_token):
        return templates.TemplateResponse(
            request=request,
            name="auth/register.html",
            context={
                "csrf_token": generate_csrf_token("auth"),
                "error": "Security validation failed. Please try again.",
                "current_user": None
            },
            status_code=400
        )

    try:
        req = RegisterRequest(
            email=email,
            password=password,
            full_name=full_name,
            phone_number=phone_number,
            role=role,
            organization_name=organization_name,
            license_number=license_number,
            address=address
        )
        user = auth_service.register_user(db, req)
        token = auth_service.create_token_for_user(user)
        
        target_url = "/dispatch" if role in ["admin", "dispatcher"] else ("/provider/dashboard" if role == "provider" else "/dashboard")
        res = RedirectResponse(target_url, status_code=status.HTTP_303_SEE_OTHER)
        res.set_cookie(
            key=settings.COOKIE_NAME,
            value=token.access_token,
            max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            httponly=True,
            samesite="lax",
            secure=False
        )
        return res
    except Exception as e:
        detail = getattr(e, "detail", str(e))
        return templates.TemplateResponse(
            request=request,
            name="auth/register.html",
            context={
                "csrf_token": generate_csrf_token("auth"),
                "error": detail,
                "current_user": None
            },
            status_code=400
        )


@router.get("/logout")
@router.get("/signout")
@router.get("/sign-out")
def logout_view():
    res = RedirectResponse("/login", status_code=status.HTTP_302_FOUND)
    res.delete_cookie(key=settings.COOKIE_NAME)
    return res
