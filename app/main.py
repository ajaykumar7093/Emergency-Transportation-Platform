from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import logger
from app.core.database import Base, engine, SessionLocal
from app.utils.seed import seed_database
from app.api.v1.api import api_router
from app.websocket.endpoints import ws_router
from app.web.routes import (
    auth_views,
    dispatch_views,
    user_views,
    driver_views,
    provider_views,
    admin_views
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.PROJECT_NAME} v{settings.VERSION}...")
    try:
        # Verify database tables & run initial seed if empty
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        try:
            seed_database(db)
        finally:
            db.close()
    except Exception as e:
        logger.warning(f"Database startup check warning: {e}")
    yield
    logger.info("Shutting down emergency dispatch services.")


app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version=settings.VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static Files
app.mount("/static", StaticFiles(directory="static"), name="static")

# REST API Routers
app.include_router(api_router, prefix=settings.API_V1_STR)

# WebSocket Router
app.include_router(ws_router)

# Jinja2 Server-Rendered Web View Routers
app.include_router(auth_views.router)
app.include_router(dispatch_views.router)
app.include_router(user_views.router)
app.include_router(driver_views.router)
app.include_router(provider_views.router)
app.include_router(admin_views.router)


from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="templates")

def is_html_request(request: Request) -> bool:
    accept = request.headers.get("accept", "")
    return "text/html" in accept or "application/xhtml+xml" in accept or "*/*" in accept


@app.get("/")
def root_redirect():
    return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)


# Route Aliases & Quick Redirects
@app.get("/admin")
@app.get("/admin/")
@app.get("/admin/dashboard")
def admin_redirect():
    return RedirectResponse(url="/dispatch", status_code=status.HTTP_302_FOUND)


@app.get("/driver")
@app.get("/driver/")
def driver_redirect():
    return RedirectResponse(url="/driver/dashboard", status_code=status.HTTP_302_FOUND)


@app.get("/provider")
@app.get("/provider/")
def provider_redirect():
    return RedirectResponse(url="/provider/dashboard", status_code=status.HTTP_302_FOUND)


@app.get("/user")
@app.get("/user/")
def user_redirect():
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_302_FOUND)


@app.get("/emergency")
def emergency_redirect():
    return RedirectResponse(url="/emergency/new", status_code=status.HTTP_302_FOUND)


@app.get("/emergencies")
def emergencies_redirect():
    return RedirectResponse(url="/dispatch", status_code=status.HTTP_302_FOUND)


@app.get("/vehicles")
@app.get("/fleet")
def fleet_redirect():
    return RedirectResponse(url="/admin/fleet", status_code=status.HTTP_302_FOUND)


@app.get("/analytics")
def analytics_redirect():
    return RedirectResponse(url="/admin/analytics", status_code=status.HTTP_302_FOUND)


@app.get("/audit")
@app.get("/audit-logs")
def audit_redirect():
    return RedirectResponse(url="/admin/audit-logs", status_code=status.HTTP_302_FOUND)


@app.get("/integrations")
def integrations_redirect():
    return RedirectResponse(url="/admin/integrations", status_code=status.HTTP_302_FOUND)


@app.get("/tracking")
def tracking_redirect():
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_302_FOUND)


@app.get("/map")
@app.get("/hospitals")
def dispatch_alias_redirect():
    return RedirectResponse(url="/dispatch", status_code=status.HTTP_302_FOUND)


# Global Exception Handlers
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if request.url.path.startswith(settings.API_V1_STR) or not is_html_request(request):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail}
        )

    if exc.status_code == 401:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
    elif exc.status_code == 404:
        return templates.TemplateResponse(
            request=request,
            name="components/error_page.html",
            context={
                "status_code": 404,
                "title": "Page Not Found",
                "message": str(exc.detail) if exc.detail != "Not Found" else "The requested page or incident record could not be found.",
                "back_url": request.headers.get("referer", "/dashboard")
            },
            status_code=404
        )
    elif exc.status_code == 403:
        return templates.TemplateResponse(
            request=request,
            name="components/error_page.html",
            context={
                "status_code": 403,
                "title": "Access Restricted",
                "message": str(exc.detail) if exc.detail != "Forbidden" else "You do not have administrative privileges for this area.",
                "back_url": "/dashboard"
            },
            status_code=403
        )
    else:
        return templates.TemplateResponse(
            request=request,
            name="components/error_page.html",
            context={
                "status_code": exc.status_code,
                "title": f"HTTP {exc.status_code}",
                "message": str(exc.detail),
                "back_url": "/dashboard"
            },
            status_code=exc.status_code
        )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    if request.url.path.startswith(settings.API_V1_STR) or not is_html_request(request):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": jsonable_encoder(exc.errors())}
        )

    # Format human-readable message for browser forms
    errors = []
    for err in exc.errors():
        loc = err.get("loc", [])
        field_name = loc[-1] if loc else "input"
        msg = err.get("msg", "Invalid value")
        errors.append(f"{field_name}: {msg}")
    err_text = "; ".join(errors)

    return templates.TemplateResponse(
        request=request,
        name="components/error_page.html",
        context={
            "status_code": 422,
            "title": "Form Input Error",
            "message": f"Unable to process form submission. Please check: {err_text}",
            "back_url": request.headers.get("referer", "/dashboard")
        },
        status_code=422
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled server error on {request.url.path}: {exc}")
    if request.url.path.startswith(settings.API_V1_STR) or not is_html_request(request):
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal server error"}
        )

    return templates.TemplateResponse(
        request=request,
        name="components/error_page.html",
        context={
            "status_code": 500,
            "title": "Platform Error",
            "message": "An unexpected error occurred while processing your request. Please try again or return to the console.",
            "back_url": "/dashboard"
        },
        status_code=500
    )


@app.get("/health")
def health_check():
    return {
        "status": "HEALTHY",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT
    }
