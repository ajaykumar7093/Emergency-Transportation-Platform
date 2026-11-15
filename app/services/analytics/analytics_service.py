import io
import csv
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.repositories.analytics_repository import analytics_repository
from app.models.emergency import EmergencyRequest
from app.schemas.analytics import AnalyticsOverviewResponse


class AnalyticsService:
    def get_dashboard_analytics(self, db: Session) -> AnalyticsOverviewResponse:
        return analytics_repository.get_overview_report(db)

    def export_emergencies_csv(self, db: Session) -> str:
        emergencies = db.query(EmergencyRequest).order_by(EmergencyRequest.requested_at.desc()).all()
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Headers
        writer.writerow([
            "Tracking Code",
            "Status",
            "Category",
            "Priority",
            "Caller Name",
            "Caller Phone",
            "Patient Name",
            "Pickup Address",
            "Destination Address",
            "Requested At",
            "Assigned At",
            "Arrived Pickup At",
            "Completed At",
            "Cancelled At"
        ])

        for e in emergencies:
            writer.writerow([
                e.tracking_code,
                e.current_status,
                e.category.name if e.category else "",
                e.priority.code if e.priority else "",
                e.caller_name,
                e.caller_phone,
                e.patient_name or "",
                e.pickup_address,
                e.destination_address or "",
                e.requested_at.isoformat() if e.requested_at else "",
                e.assigned_at.isoformat() if e.assigned_at else "",
                e.pickup_arrived_at.isoformat() if e.pickup_arrived_at else "",
                e.completed_at.isoformat() if e.completed_at else "",
                e.cancelled_at.isoformat() if e.cancelled_at else ""
            ])

        return output.getvalue()


analytics_service = AnalyticsService()
