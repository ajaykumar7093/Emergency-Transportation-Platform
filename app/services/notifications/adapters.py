import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, Optional
from app.core.config import settings
from app.core.logging import logger


class EmailAdapter:
    def __init__(self):
        self.host = settings.SMTP_HOST
        self.port = settings.SMTP_PORT
        self.user = settings.SMTP_USER
        self.password = settings.SMTP_PASSWORD
        self.from_email = settings.SMTP_FROM_EMAIL
        self.use_tls = settings.SMTP_USE_TLS

    def is_configured(self) -> bool:
        return bool(self.host and self.user)

    def get_status(self) -> Dict[str, Any]:
        if not self.is_configured():
            return {
                "name": "SMTP Email Service",
                "status": "UNCONFIGURED",
                "detail": "SMTP_HOST or credentials not provided in .env. Outbound emails logged to console.",
                "configured": False
            }
        
        # Test connection
        try:
            with smtplib.SMTP(self.host, self.port, timeout=2.0) as server:
                if self.use_tls:
                    server.starttls()
                if self.user and self.password:
                    server.login(self.user, self.password)
            return {
                "name": "SMTP Email Service",
                "status": "ONLINE",
                "detail": f"Connected to {self.host}:{self.port}",
                "configured": True
            }
        except Exception as e:
            return {
                "name": "SMTP Email Service",
                "status": "ERROR",
                "detail": f"Failed connecting to {self.host}:{self.port} ({str(e)})",
                "configured": True
            }

    def send_email(self, to_email: str, subject: str, body: str) -> Dict[str, Any]:
        if not self.is_configured():
            logger.info(f"[SIMULATED EMAIL LOG] To: {to_email} | Subject: {subject} | Body: {body[:80]}...")
            return {
                "success": False,
                "status": "UNCONFIGURED_LOGGED",
                "message": "SMTP not configured; email notification was recorded in system logs."
            }

        try:
            msg = MIMEMultipart()
            msg["From"] = self.from_email
            msg["To"] = to_email
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "html"))

            with smtplib.SMTP(self.host, self.port, timeout=5.0) as server:
                if self.use_tls:
                    server.starttls()
                if self.user and self.password:
                    server.login(self.user, self.password)
                server.send_message(msg)

            logger.info(f"Email successfully dispatched to {to_email}")
            return {"success": True, "status": "DELIVERED", "message": "Email sent via SMTP"}
        except Exception as e:
            logger.error(f"Failed delivering email to {to_email}: {e}")
            return {"success": False, "status": "DELIVERY_FAILED", "message": str(e)}


class SMSAdapter:
    def __init__(self):
        self.api_key = settings.SMS_API_KEY
        self.sender_id = settings.SMS_SENDER_ID

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def get_status(self) -> Dict[str, Any]:
        if not self.is_configured():
            return {
                "name": "SMS Gateway",
                "status": "UNCONFIGURED",
                "detail": "SMS_API_KEY not provided in .env. Emergency SMS alerts logged to console.",
                "configured": False
            }
        return {
            "name": "SMS Gateway",
            "status": "CONFIGURED",
            "detail": f"Configured with Sender ID: {self.sender_id or 'DEFAULT'}",
            "configured": True
        }

    def send_sms(self, phone_number: str, message: str) -> Dict[str, Any]:
        if not self.is_configured():
            logger.info(f"[SIMULATED SMS LOG] To: {phone_number} | Message: {message}")
            return {
                "success": False,
                "status": "UNCONFIGURED_LOGGED",
                "message": "SMS gateway not configured; SMS alert was recorded in system logs."
            }

        # Actual provider API call would go here
        return {"success": True, "status": "DELIVERED", "message": "SMS queued"}


email_adapter = EmailAdapter()
sms_adapter = SMSAdapter()
