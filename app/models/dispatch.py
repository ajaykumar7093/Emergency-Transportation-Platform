from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Float, Text, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base


class VehicleAssignment(Base):
    __tablename__ = "vehicle_assignments"

    id = Column(Integer, primary_key=True, index=True)
    emergency_id = Column(Integer, ForeignKey("emergency_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    driver_id = Column(Integer, ForeignKey("drivers.id", ondelete="SET NULL"), nullable=True, index=True)
    dispatcher_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    assigned_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    accepted_at = Column(DateTime, nullable=True)
    rejected_at = Column(DateTime, nullable=True)
    
    # PENDING, ACCEPTED, REJECTED, COMPLETED, CANCELLED
    status = Column(String(30), default="PENDING", nullable=False, index=True)
    
    # Audit & Override
    is_dispatcher_override = Column(Boolean, default=False, nullable=False)
    override_reason = Column(Text, nullable=True)
    allocation_score = Column(Float, nullable=True)
    allocation_metadata = Column(JSON, nullable=True)  # Stores score breakdown, weights, alternatives considered

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    emergency = relationship("EmergencyRequest", back_populates="assignments")
    vehicle = relationship("Vehicle", back_populates="assignments", lazy="joined")
    driver = relationship("Driver", back_populates="assignments", lazy="joined")
    dispatcher = relationship("User")
    trip = relationship("Trip", back_populates="assignment", uselist=False, cascade="all, delete-orphan")


class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    assignment_id = Column(Integer, ForeignKey("vehicle_assignments.id", ondelete="CASCADE"), unique=True, nullable=False)
    emergency_id = Column(Integer, ForeignKey("emergency_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    driver_id = Column(Integer, ForeignKey("drivers.id", ondelete="CASCADE"), nullable=False, index=True)

    start_odometer = Column(Float, nullable=True)
    end_odometer = Column(Float, nullable=True)
    
    started_at = Column(DateTime, nullable=True)
    arrived_pickup_at = Column(DateTime, nullable=True)
    patient_boarded_at = Column(DateTime, nullable=True)
    arrived_destination_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    total_distance_km = Column(Float, default=0.0, nullable=True)
    duration_minutes = Column(Float, default=0.0, nullable=True)
    route_geojson = Column(Text, nullable=True)

    # Status: NOT_STARTED, EN_ROUTE_TO_PICKUP, ARRIVED_AT_PICKUP, PATIENT_ONBOARD, EN_ROUTE_TO_DESTINATION, COMPLETED, CANCELLED
    status = Column(String(50), default="NOT_STARTED", nullable=False, index=True)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    assignment = relationship("VehicleAssignment", back_populates="trip")
    emergency = relationship("EmergencyRequest")
    vehicle = relationship("Vehicle", back_populates="trips")
    driver = relationship("Driver", back_populates="trips")
    history = relationship("TripStatusHistory", back_populates="trip", order_by="TripStatusHistory.recorded_at", cascade="all, delete-orphan")


class TripStatusHistory(Base):
    __tablename__ = "trip_status_history"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    from_status = Column(String(50), nullable=True)
    to_status = Column(String(50), nullable=False)
    driver_id = Column(Integer, ForeignKey("drivers.id", ondelete="SET NULL"), nullable=True)
    notes = Column(Text, nullable=True)
    recorded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    trip = relationship("Trip", back_populates="history")
    driver = relationship("Driver")
