from typing import Optional, List, Dict
from pydantic import BaseModel


class OverviewMetrics(BaseModel):
    total_emergency_requests: int
    active_emergencies: int
    critical_emergencies: int
    available_vehicles: int
    assigned_vehicles: int
    offline_vehicles: int
    active_providers: int
    average_response_time_minutes: float
    average_assignment_time_minutes: float
    vehicle_utilization_rate_percent: float


class CategoryDistribution(BaseModel):
    category_name: str
    count: int
    percentage: float


class PriorityDistribution(BaseModel):
    priority_name: str
    code: str
    count: int
    color_hex: str


class ResponseTimeTrendItem(BaseModel):
    time_label: str
    avg_minutes: float
    count: int


class AnalyticsOverviewResponse(BaseModel):
    metrics: OverviewMetrics
    category_distribution: List[CategoryDistribution]
    priority_distribution: List[PriorityDistribution]
    recent_trend: List[ResponseTimeTrendItem]
