import httpx
from typing import Tuple, Dict, Any, Optional
from app.core.config import settings
from app.utils.geo import haversine_distance_km, estimate_travel_time_minutes
from app.core.logging import logger


class RoutingService:
    def __init__(self):
        self.osrm_base_url = settings.OSRM_BASE_URL.rstrip("/")
        self._last_status = "UNKNOWN"

    def estimate_route(
        self,
        origin_lat: float,
        origin_lon: float,
        dest_lat: float,
        dest_lon: float
    ) -> Tuple[float, float, str]:
        """
        Calculates distance (km) and estimated travel time (minutes).
        Returns: (distance_km, duration_minutes, routing_provider)
        """
        # Try OSRM routing service
        try:
            url = f"{self.osrm_base_url}/route/v1/driving/{origin_lon},{origin_lat};{dest_lon},{dest_lat}?overview=false"
            with httpx.Client(timeout=2.0) as client:
                response = client.get(url)
                if response.status_code == 200:
                    data = response.json()
                    if data.get("code") == "Ok" and data.get("routes"):
                        route = data["routes"][0]
                        distance_meters = route.get("distance", 0.0)
                        duration_seconds = route.get("duration", 0.0)
                        
                        distance_km = round(distance_meters / 1000.0, 2)
                        duration_min = round(max(duration_seconds / 60.0, 1.0), 1)
                        
                        self._last_status = "ONLINE"
                        return distance_km, duration_min, "OSRM_ONLINE"
        except Exception as e:
            logger.debug(f"OSRM routing query failed ({e}). Using Haversine mathematical model.")

        # Fallback to high-precision Haversine distance + urban travel velocity model
        distance_km = haversine_distance_km(origin_lat, origin_lon, dest_lat, dest_lon)
        # For road travel, actual driving distance is typically 1.25x-1.35x Manhattan/curved network factor
        estimated_road_distance_km = round(distance_km * 1.3, 2)
        duration_min = estimate_travel_time_minutes(estimated_road_distance_km, average_speed_kmh=42.0)
        self._last_status = "FALLBACK_HAVERSINE"
        return estimated_road_distance_km, duration_min, "HAVERSINE_ESTIMATOR"

    def get_integration_status(self) -> Dict[str, Any]:
        """Checks and returns the live integration status of the routing provider."""
        try:
            # Query small test coordinate
            url = f"{self.osrm_base_url}/route/v1/driving/77.5946,12.9716;77.5950,12.9720?overview=false"
            with httpx.Client(timeout=1.5) as client:
                res = client.get(url)
                if res.status_code == 200:
                    return {
                        "provider": "OSRM (Open Source Routing Machine)",
                        "status": "ONLINE",
                        "endpoint": self.osrm_base_url,
                        "description": "Live real-time road network routing active."
                    }
        except Exception:
            pass

        return {
            "provider": "Haversine Kinematic Model (OSRM Fallback)",
            "status": "FALLBACK_MODE",
            "endpoint": self.osrm_base_url,
            "description": "OSRM unreachable or rate-limited; operating in robust mathematical routing mode."
        }


routing_service = RoutingService()
