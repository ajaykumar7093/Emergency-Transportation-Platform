import math
from datetime import datetime, timezone
from typing import Tuple, Optional
from app.core.config import settings


def is_valid_latitude(lat: float) -> bool:
    return lat is not None and -90.0 <= lat <= 90.0


def is_valid_longitude(lon: float) -> bool:
    return lon is not None and -180.0 <= lon <= 180.0


def is_valid_coordinate(lat: float, lon: float) -> bool:
    return is_valid_latitude(lat) and is_valid_longitude(lon)


def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Computes great-circle distance between two GPS coordinates on Earth in kilometers.
    Uses high-precision Haversine formula.
    """
    if not (is_valid_coordinate(lat1, lon1) and is_valid_coordinate(lat2, lon2)):
        raise ValueError("Invalid GPS coordinates provided for Haversine distance.")
    
    # Earth radius in kilometers
    R = 6371.0088

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) * (math.sin(delta_lambda / 2.0) ** 2))
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))

    distance = R * c
    return round(distance, 3)


def estimate_travel_time_minutes(
    distance_km: float,
    average_speed_kmh: float = 40.0,
    traffic_factor: float = 1.2
) -> float:
    """
    Estimates travel time in minutes based on distance, baseline emergency vehicle speed,
    and city traffic factor (default +20% for urban delay / intersections).
    """
    if distance_km <= 0:
        return 0.5  # Immediate vicinity
    
    effective_speed = max(average_speed_kmh / traffic_factor, 10.0)  # Min 10 km/h in dense traffic
    hours = distance_km / effective_speed
    minutes = hours * 60.0
    return round(max(minutes, 1.0), 1)


def calculate_bearing(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculates initial compass bearing from start point to destination in degrees (0..360).
    """
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_lambda = math.radians(lon2 - lon1)

    y = math.sin(delta_lambda) * math.cos(phi2)
    x = (math.cos(phi1) * math.sin(phi2) -
         math.sin(phi1) * math.cos(phi2) * math.cos(delta_lambda))
    
    bearing_rad = math.atan2(y, x)
    bearing_deg = (math.degrees(bearing_rad) + 360.0) % 360.0
    return round(bearing_deg, 1)


def is_location_stale(
    recorded_at: datetime,
    threshold_seconds: Optional[int] = None
) -> Tuple[bool, int]:
    """
    Checks if a GPS timestamp is older than threshold_seconds.
    Returns (is_stale, age_seconds).
    """
    if recorded_at is None:
        return True, 999999
    
    if threshold_seconds is None:
        threshold_seconds = settings.LOCATION_STALE_THRESHOLD_SECONDS

    now = datetime.now(timezone.utc)
    if recorded_at.tzinfo is None:
        # Assume UTC if naive
        recorded_at = recorded_at.replace(tzinfo=timezone.utc)

    age_seconds = int((now - recorded_at).total_seconds())
    is_stale = age_seconds > threshold_seconds
    return is_stale, max(0, age_seconds)
