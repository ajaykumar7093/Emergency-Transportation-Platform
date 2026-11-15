from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Float, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class EmergencyPriority(Base):
    __tablename__ = "emergency_priorities"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)  # CRITICAL, HIGH, MEDIUM, LOW
    name = Column(String(100), nullable=False)
    level = Column(Integer, unique=True, nullable=False)  # 1 (highest) to 4 (lowest)
    max_response_time_minutes = Column(Integer, nullable=False)
    color_hex = Column(String(10), default="#dc3545", nullable=False)
    description = Column(String(255), nullable=True)

    requests = relationship("EmergencyRequest", back_populates="priority")
    default_categories = relationship("EmergencyCategory", back_populates="default_priority")


class EmergencyCategory(Base):
    __tablename__ = "emergency_categories"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)  # CARDIAC, TRAUMA, RESPIRATORY, PREGNANCY, STROKE, ACCIDENT, GENERAL
    name = Column(String(100), nullable=False)
    default_priority_id = Column(Integer, ForeignKey("emergency_priorities.id", ondelete="RESTRICT"), nullable=False)
    required_vehicle_type_id = Column(Integer, ForeignKey("vehicle_types.id", ondelete="SET NULL"), nullable=True)
    description = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    default_priority = relationship("EmergencyPriority", back_populates="default_categories")
    required_vehicle_type = relationship("VehicleType", back_populates="emergency_categories")
    requests = relationship("EmergencyRequest", back_populates="category")


class EmergencyRequest(Base):
    __tablename__ = "emergency_requests"

    id = Column(Integer, primary_key=True, index=True)
    tracking_code = Column(String(50), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("emergency_categories.id", ondelete="RESTRICT"), nullable=False, index=True)
    priority_id = Column(Integer, ForeignKey("emergency_priorities.id", ondelete="RESTRICT"), nullable=False, index=True)
    description = Column(Text, nullable=True)
    
    # Caller & Patient Details
    caller_name = Column(String(150), nullable=False)
    caller_phone = Column(String(30), nullable=False)
    patient_name = Column(String(150), nullable=True)
    patient_age = Column(Integer, nullable=True)
    patient_gender = Column(String(20), nullable=True)
    patient_condition = Column(Text, nullable=True)
    passenger_count = Column(Integer, default=1, nullable=False)

    # Locations
    pickup_address = Column(String(255), nullable=False)
    pickup_latitude = Column(Float, nullable=False)
    pickup_longitude = Column(Float, nullable=False)
    destination_address = Column(String(255), nullable=True)
    destination_latitude = Column(Float, nullable=True)
    destination_longitude = Column(Float, nullable=True)

    # Lifecycle State
    # Statuses: SUBMITTED, UNDER_REVIEW, SEARCHING_VEHICLES, VEHICLE_ASSIGNED, DRIVER_ACCEPTED,
    #           EN_ROUTE_TO_PICKUP, ARRIVED_AT_PICKUP, PATIENT_ONBOARD, EN_ROUTE_TO_DESTINATION,
    #           COMPLETED, CANCELLED, UNFULFILLED
    current_status = Column(String(50), default="SUBMITTED", nullable=False, index=True)

    # Operational Timestamps
    requested_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    assigned_at = Column(DateTime, nullable=True)
    pickup_arrived_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    cancellation_reason = Column(Text, nullable=True)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    user = relationship("User", back_populates="emergency_requests")
    category = relationship("EmergencyCategory", back_populates="requests", lazy="joined")
    priority = relationship("EmergencyPriority", back_populates="requests", lazy="joined")
    status_history = relationship("EmergencyStatusHistory", back_populates="emergency", order_by="EmergencyStatusHistory.created_at", cascade="all, delete-orphan")
    assignments = relationship("VehicleAssignment", back_populates="emergency", order_by="desc(VehicleAssignment.assigned_at)", cascade="all, delete-orphan")
    feedback = relationship("Feedback", back_populates="emergency", uselist=False, cascade="all, delete-orphan")

    @property
    def active_assignment(self):
        for a in self.assignments:
            if a.status in ("PENDING", "ACCEPTED"):
                return a
        return None


class EmergencyStatusHistory(Base):
    __tablename__ = "emergency_status_history"

    id = Column(Integer, primary_key=True, index=True)
    emergency_id = Column(Integer, ForeignKey("emergency_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    from_status = Column(String(50), nullable=True)
    to_status = Column(String(50), nullable=False)
    changed_by_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    emergency = relationship("EmergencyRequest", back_populates="status_history")
    changed_by = relationship("User")
