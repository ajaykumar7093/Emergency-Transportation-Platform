import math
from typing import Generator
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.engine import Engine
from app.core.config import settings
from app.core.logging import logger

Base = declarative_base()

def get_engine_url() -> str:
    # Check if PostgreSQL is available or if fallback is configured
    return settings.DATABASE_URL

def create_db_engine():
    database_url = get_engine_url()
    connect_args = {}
    
    if database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
        engine = create_engine(
            database_url,
            connect_args=connect_args,
            echo=False
        )
        # Register math functions in sqlite for haversine distance calculation
        @event.listens_for(engine, "connect")
        def register_sqlite_functions(dbapi_connection, connection_record):
            try:
                dbapi_connection.create_function("acos", 1, math.acos)
                dbapi_connection.create_function("cos", 1, math.cos)
                dbapi_connection.create_function("sin", 1, math.sin)
                dbapi_connection.create_function("radians", 1, math.radians)
            except Exception as e:
                logger.warning(f"Could not register custom SQLite math functions: {e}")
        return engine
    else:
        # PostgreSQL / other production DB
        try:
            engine = create_engine(
                database_url,
                pool_pre_ping=True,
                pool_size=10,
                max_overflow=20,
                connect_args={"connect_timeout": settings.DATABASE_CONNECT_TIMEOUT}
            )
            # Test connection
            with engine.connect() as conn:
                pass
            logger.info("Successfully connected to primary PostgreSQL database.")
            return engine
        except Exception as e:
            logger.warning(
                f"Could not connect to PostgreSQL at {database_url} ({e}). "
                "Falling back to local SQLite database for development/testing."
            )
            fallback_url = "sqlite:///./emergency.db"
            connect_args["check_same_thread"] = False
            engine = create_engine(fallback_url, connect_args=connect_args, echo=False)
            
            @event.listens_for(engine, "connect")
            def register_sqlite_functions(dbapi_connection, connection_record):
                try:
                    dbapi_connection.create_function("acos", 1, math.acos)
                    dbapi_connection.create_function("cos", 1, math.cos)
                    dbapi_connection.create_function("sin", 1, math.sin)
                    dbapi_connection.create_function("radians", 1, math.radians)
                except Exception:
                    pass
            return engine

engine = create_db_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db() -> Generator:
    """Dependency for obtaining database sessions per request"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
