from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.models.notification import Notification
from app.models.user import User
from app.services.notifications.adapters import email_adapter, sms_adapter
from app.core.logging import logger


class NotificationService:
    def create_notification(
        self,
        db: Session,
        user_id: int,
        title: str,
        message: str,
        notification_type: str,
        metadata_json: Optional[Dict[str, Any]] = None,
        channels: Optional[List[str]] = None
    ) -> Notification:
        channels = channels or ["IN_APP"]

        # 1. Create In-App persistent notification
        notif = Notification(
            user_id=user_id,
            title=title,
            message=message,
            notification_type=notification_type,
            channel=",".join(channels),
            is_read=False,
            metadata_json=metadata_json
        )
        db.add(notif)
        db.commit()
        db.refresh(notif)

        # 2. Lookup user contact details for external channels
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            if "EMAIL" in channels and user.email:
                email_adapter.send_email(
                    to_email=user.email,
                    subject=f"Emergency Alert: {title}",
                    body=f"<p>{message}</p>"
                )
            if "SMS" in channels and user.phone_number:
                sms_adapter.send_sms(
                    phone_number=user.phone_number,
                    message=f"EMERGENCY: {title}. {message}"
                )

        return notif

    def get_user_notifications(self, db: Session, user_id: int, limit: int = 20) -> List[Notification]:
        return db.query(Notification).filter(
            Notification.user_id == user_id
        ).order_by(Notification.created_at.desc()).limit(limit).all()

    def mark_as_read(self, db: Session, notification_id: int, user_id: int) -> bool:
        notif = db.query(Notification).filter(
            Notification.id == notification_id,
            Notification.user_id == user_id
        ).first()
        if notif:
            notif.is_read = True
            db.commit()
            return True
        return False


notification_service = NotificationService()
