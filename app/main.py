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


@app.get("/")
def root_redirect():
    return RedirectResponse(url="/login")


# Global Exception Handlers
@app.exception_handler(401)
async def unauthorized_exception_handler(request: Request, exc):
    # Check if this is an API call or a web browser navigation
    if request.url.path.startswith(settings.API_V1_STR):
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"detail": getattr(exc, "detail", "Not authenticated")}
        )
    return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)


@app.get("/health")
def health_check():
    return {
        "status": "HEALTHY",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT
    }
