from datetime import datetime, timezone, timedelta
from app.core.config import settings
from app.utils.geo import is_location_stale
from app.models.vehicle import VehicleLocation


def test_driver_duty_status_toggle(client, driver_token):
    """Scenario 14: Driver duty status toggle with authentication"""
    # Go on duty
    res_on = client.patch(
        f"{settings.API_V1_STR}/drivers/duty?is_on_duty=true",
        headers={"Authorization": f"Bearer {driver_token}"}
    )
    assert res_on.status_code == 200
    assert res_on.json()["is_on_duty"] is True

    # Go off duty
    res_off = client.patch(
        f"{settings.API_V1_STR}/drivers/duty?is_on_duty=false",
        headers={"Authorization": f"Bearer {driver_token}"}
    )
    assert res_off.status_code == 200
    assert res_off.json()["is_on_duty"] is False


def test_live_tracking_updates_ingestion(client, driver_token):
    """Scenario 11: Ingesting GPS telemetry updates from authenticated driver"""
    payload = {
        "latitude": 12.9716,
        "longitude": 77.5946,
        "speed": 42.5,
        "heading": 120.0,
        "accuracy": 4.5,
        "vehicle_id": 1
    }
    res = client.post(
        f"{settings.API_V1_STR}/tracking/location",
        json=payload,
        headers={"Authorization": f"Bearer {driver_token}"}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["latitude"] == 12.9716
    assert data["longitude"] == 77.5946
    assert data["speed"] == 42.5
    assert data["is_stale"] is False

    # Fetch vehicle tracking endpoint
    fetch_res = client.get(
        f"{settings.API_V1_STR}/tracking/vehicles/1",
        headers={"Authorization": f"Bearer {driver_token}"}
    )
    assert fetch_res.status_code == 200
    assert fetch_res.json()["latitude"] == 12.9716


def test_stale_gps_detection(db_session):
    """Scenario 12: Stale GPS detection for timestamps older than threshold"""
    # 1. Fresh timestamp (10 seconds ago)
    fresh_time = datetime.now(timezone.utc) - timedelta(seconds=10)
    is_stale, age = is_location_stale(fresh_time, threshold_seconds=300)
    assert is_stale is False
    assert age <= 15

    # 2. Stale timestamp (10 minutes / 600 seconds ago)
    stale_time = datetime.now(timezone.utc) - timedelta(seconds=600)
    is_stale_2, age_2 = is_location_stale(stale_time, threshold_seconds=300)
    assert is_stale_2 is True
    assert age_2 >= 600
