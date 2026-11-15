import time
import httpx
from typing import Tuple, Dict, Any, Optional
from app.core.config import settings
from app.utils.geo import haversine_distance_km, estimate_travel_time_minutes
from app.core.logging import logger


class RoutingService:
    def __init__(self):
        self.osrm_base_url = settings.OSRM_BASE_URL.rstrip("/")
        self._last_status = "UNKNOWN"
        self._circuit_broken_until = 0.0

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
        now = time.time()
        # If circuit breaker is active (e.g. OSRM demo server timeout/offline), use Haversine immediately
        if now > self._circuit_broken_until:
            try:
                url = f"{self.osrm_base_url}/route/v1/driving/{origin_lon},{origin_lat};{dest_lon},{dest_lat}?overview=false"
                with httpx.Client(timeout=0.6) as client:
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
                # Trip circuit breaker for 60 seconds to prevent blocking sequential queries
                self._circuit_broken_until = now + 60.0
                logger.debug(f"OSRM routing query failed ({e}). Tripping circuit breaker for 60s; using Haversine.")

        # High-precision Haversine distance + urban travel velocity model
        distance_km = haversine_distance_km(origin_lat, origin_lon, dest_lat, dest_lon)
        estimated_road_distance_km = round(distance_km * 1.3, 2)
        duration_min = estimate_travel_time_minutes(estimated_road_distance_km, average_speed_kmh=42.0)
        self._last_status = "FALLBACK_HAVERSINE"
        return estimated_road_distance_km, duration_min, "HAVERSINE_ESTIMATOR"

    def get_integration_status(self) -> Dict[str, Any]:
        """Checks and returns the live integration status of the routing provider."""
        try:
            url = f"{self.osrm_base_url}/route/v1/driving/77.5946,12.9716;77.5950,12.9720?overview=false"
            with httpx.Client(timeout=0.8) as client:
                res = client.get(url)
                if res.status_code == 200:
                    return {
                        "name": "OSRM Routing Engine",
                        "status": "ONLINE",
                        "provider": self.osrm_base_url,
                        "description": "Connected to real-time road graph routing service"
                    }
        except Exception:
            pass

        return {
            "name": "OSRM Routing Engine",
            "status": "FALLBACK_STANDBY",
            "provider": "Haversine Kinematic Model (Internal Fallback)",
            "description": "External OSRM unreachable. Active mathematical geodesic distance & velocity estimator."
        }


routing_service = RoutingService()
