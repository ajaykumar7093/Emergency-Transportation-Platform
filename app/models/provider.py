from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Date, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class Provider(Base):
    __tablename__ = "providers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    organization_name = Column(String(200), nullable=False, index=True)
    license_number = Column(String(100), unique=True, nullable=False, index=True)
    contact_email = Column(String(255), nullable=False)
    contact_phone = Column(String(30), nullable=False)
    address = Column(Text, nullable=False)
    verification_status = Column(String(30), default="PENDING", nullable=False)  # PENDING, APPROVED, REJECTED
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    user = relationship("User", back_populates="provider")
    drivers = relationship("Driver", back_populates="provider", cascade="all, delete-orphan")
    vehicles = relationship("Vehicle", back_populates="provider", cascade="all, delete-orphan")


class Driver(Base):
    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    provider_id = Column(Integer, ForeignKey("providers.id", ondelete="CASCADE"), nullable=False, index=True)
    license_number = Column(String(100), unique=True, nullable=False, index=True)
    license_expiry = Column(Date, nullable=False)
    is_on_duty = Column(Boolean, default=False, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    user = relationship("User", back_populates="driver")
    provider = relationship("Provider", back_populates="drivers")
    vehicles = relationship("Vehicle", back_populates="current_driver")
    assignments = relationship("VehicleAssignment", back_populates="driver")
    trips = relationship("Trip", back_populates="driver")
    locations = relationship("VehicleLocation", back_populates="driver")
