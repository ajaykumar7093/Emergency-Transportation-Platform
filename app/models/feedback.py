from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    emergency_id = Column(Integer, ForeignKey("emergency_requests.id", ondelete="CASCADE"), unique=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    rating_overall = Column(Integer, nullable=False)  # 1 to 5
    rating_response_time = Column(Integer, nullable=True)  # 1 to 5
    rating_staff_professionalism = Column(Integer, nullable=True)  # 1 to 5
    comments = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    emergency = relationship("EmergencyRequest", back_populates="feedback")
    user = relationship("User")
