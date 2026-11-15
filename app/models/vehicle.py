from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Float, Table, Text, Date
from sqlalchemy.orm import relationship
from app.core.database import Base

vehicle_capability_associations = Table(
    "vehicle_capability_associations",
    Base.metadata,
    Column("vehicle_id", Integer, ForeignKey("vehicles.id", ondelete="CASCADE"), primary_key=True),
    Column("capability_id", Integer, ForeignKey("vehicle_capabilities.id", ondelete="CASCADE"), primary_key=True)
)

vehicle_type_capabilities = Table(
    "vehicle_type_capabilities",
    Base.metadata,
    Column("vehicle_type_id", Integer, ForeignKey("vehicle_types.id", ondelete="CASCADE"), primary_key=True),
    Column("capability_id", Integer, ForeignKey("vehicle_capabilities.id", ondelete="CASCADE"), primary_key=True)
)


class VehicleCapability(Base):
    __tablename__ = "vehicle_capabilities"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)  # VENTILATOR, DEFIBRILLATOR, OXYGEN, ECG_MONITOR, etc.
    name = Column(String(100), nullable=False)
    description = Column(String(255), nullable=True)
    category = Column(String(50), default="EQUIPMENT", nullable=False)  # EQUIPMENT, MEDICATION, SPECIALTY

    vehicles = relationship("Vehicle", secondary=vehicle_capability_associations, back_populates="capabilities")
    vehicle_types = relationship("VehicleType", secondary=vehicle_type_capabilities, back_populates="capabilities")


class VehicleType(Base):
    __tablename__ = "vehicle_types"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)  # BLS, ALS, MICU, NEONATAL, PATIENT_TRANSPORT
    name = Column(String(100), nullable=False)
    description = Column(String(255), nullable=True)
    minimum_staff = Column(Integer, default=2, nullable=False)

    capabilities = relationship("VehicleCapability", secondary=vehicle_type_capabilities, back_populates="vehicle_types")
    vehicles = relationship("Vehicle", back_populates="vehicle_type")
    emergency_categories = relationship("EmergencyCategory", back_populates="required_vehicle_type")


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    provider_id = Column(Integer, ForeignKey("providers.id", ondelete="CASCADE"), nullable=False, index=True)
    current_driver_id = Column(Integer, ForeignKey("drivers.id", ondelete="SET NULL"), nullable=True, index=True)
    registration_number = Column(String(50), unique=True, nullable=False, index=True)  # License plate
    vin = Column(String(100), unique=True, nullable=True)
    make = Column(String(100), nullable=False)
    model = Column(String(100), nullable=False)
    year = Column(Integer, nullable=False)
    vehicle_type_id = Column(Integer, ForeignKey("vehicle_types.id", ondelete="RESTRICT"), nullable=False, index=True)
    passenger_capacity = Column(Integer, default=1, nullable=False)
    operational_status = Column(String(30), default="ACTIVE", nullable=False, index=True)  # ACTIVE, MAINTENANCE, DECOMMISSIONED
    availability_status = Column(String(30), default="AVAILABLE", nullable=False, index=True)  # AVAILABLE, ASSIGNED, EN_ROUTE, OFFLINE
    approval_status = Column(String(30), default="PENDING", nullable=False, index=True)  # PENDING, APPROVED, REJECTED
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    provider = relationship("Provider", back_populates="vehicles")
    current_driver = relationship("Driver", back_populates="vehicles")
    vehicle_type = relationship("VehicleType", back_populates="vehicles", lazy="joined")
    capabilities = relationship("VehicleCapability", secondary=vehicle_capability_associations, back_populates="vehicles", lazy="joined")
    documents = relationship("VehicleDocument", back_populates="vehicle", cascade="all, delete-orphan")
    locations = relationship("VehicleLocation", back_populates="vehicle", order_by="desc(VehicleLocation.recorded_at)", cascade="all, delete-orphan")
    assignments = relationship("VehicleAssignment", back_populates="vehicle")
    trips = relationship("Trip", back_populates="vehicle")

    @property
    def latest_location(self):
        return self.locations[0] if self.locations else None


class VehicleDocument(Base):
    __tablename__ = "vehicle_documents"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    document_type = Column(String(50), nullable=False)  # REGISTRATION, INSURANCE, FITNESS, PERMIT
    document_number = Column(String(100), nullable=False)
    file_url = Column(String(255), nullable=True)
    expiry_date = Column(Date, nullable=False)
    verification_status = Column(String(30), default="PENDING", nullable=False)  # PENDING, VERIFIED, EXPIRED, REJECTED
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    vehicle = relationship("Vehicle", back_populates="documents")


class VehicleLocation(Base):
    __tablename__ = "vehicle_locations"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    driver_id = Column(Integer, ForeignKey("drivers.id", ondelete="SET NULL"), nullable=True, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    speed = Column(Float, default=0.0, nullable=True)  # km/h
    heading = Column(Float, default=0.0, nullable=True)  # degrees 0-360
    accuracy = Column(Float, default=0.0, nullable=True)  # meters
    recorded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    is_stale = Column(Boolean, default=False, nullable=False, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    vehicle = relationship("Vehicle", back_populates="locations")
    driver = relationship("Driver", back_populates="locations")
