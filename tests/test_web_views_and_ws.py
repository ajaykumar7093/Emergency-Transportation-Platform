import pytest
import asyncio
from app.core.config import settings
from app.websocket.connection_manager import ws_manager


def test_public_web_pages(client):
    # Test root redirects to /login
    res = client.get("/", follow_redirects=False)
    assert res.status_code in [302, 307]
    assert res.headers["location"] == "/login"

    # Test login page renders HTML
    res = client.get("/login")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert "Emergency Operations Login" in res.text
    assert "Sign In to Platform" in res.text

    # Test register page renders HTML
    res = client.get("/register")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert "Create an Account" in res.text


def test_authenticated_citizen_views(client, user_token):
    auth_headers = {"Authorization": f"Bearer {user_token}"}
    client.cookies.set(settings.COOKIE_NAME, user_token)

    # User dashboard
    res = client.get("/dashboard", headers=auth_headers)
    assert res.status_code == 200
    assert "Emergency Transportation" in res.text
    assert "REQUEST EMERGENCY AMBULANCE" in res.text

    # New emergency request form
    res = client.get("/emergency/new", headers=auth_headers)
    assert res.status_code == 200
    assert "Request Emergency Transportation" in res.text
    assert "Emergency Category" in res.text


def test_authenticated_dispatcher_views(client, dispatcher_token):
    auth_headers = {"Authorization": f"Bearer {dispatcher_token}"}
    client.cookies.set(settings.COOKIE_NAME, dispatcher_token)

    # Dispatch dashboard
    res = client.get("/dispatch", headers=auth_headers)
    assert res.status_code == 200
    assert "Central Emergency Dispatch Console" in res.text
    assert "Active Emergencies" in res.text

    # Fleet view
    res = client.get("/admin/fleet", headers=auth_headers)
    assert res.status_code == 200
    assert "Fleet Registry" in res.text

    # Analytics view
    res = client.get("/admin/analytics", headers=auth_headers)
    assert res.status_code == 200
    assert "Operational Analytics" in res.text


def test_authenticated_admin_views(client, admin_token):
    auth_headers = {"Authorization": f"Bearer {admin_token}"}
    client.cookies.set(settings.COOKIE_NAME, admin_token)

    # Audit logs
    res = client.get("/admin/audit-logs", headers=auth_headers)
    assert res.status_code == 200
    assert "Audit Trail Logs" in res.text

    # Settings & Integrations
    res = client.get("/admin/integrations", headers=auth_headers)
    assert res.status_code == 200
    assert "Integration Status" in res.text


def test_authenticated_provider_and_driver_views(client):
    # Provider login
    provider_login = client.post(
        f"{settings.API_V1_STR}/auth/login",
        json={"email": "provider@emergency.org", "password": "Provider@123"}
    )
    assert provider_login.status_code == 200
    prov_token = provider_login.json()["access_token"]
    prov_headers = {"Authorization": f"Bearer {prov_token}"}
    client.cookies.set(settings.COOKIE_NAME, prov_token)

    res = client.get("/provider/dashboard", headers=prov_headers)
    assert res.status_code == 200
    assert "Registered Fleet" in res.text
    assert "Employed Drivers" in res.text

    # Driver login
    driver_login = client.post(
        f"{settings.API_V1_STR}/auth/login",
        json={"email": "driver1@emergency.org", "password": "Driver@123"}
    )
    assert driver_login.status_code == 200
    driv_token = driver_login.json()["access_token"]
    driv_headers = {"Authorization": f"Bearer {driv_token}"}
    client.cookies.set(settings.COOKIE_NAME, driv_token)

    res = client.get("/driver/dashboard", headers=driv_headers)
    assert res.status_code == 200
    assert "Driver & Paramedic Console" in res.text


def test_websocket_tracking_and_dispatch(client):
    emergency_id = 999
    with client.websocket_connect(f"/ws/tracking/{emergency_id}") as websocket:
        # Broadcast a simulated telemetry frame into the room using connection manager
        test_payload = {
            "latitude": 12.9716,
            "longitude": 77.5946
        }
        asyncio.run(ws_manager.broadcast_tracking(emergency_id, test_payload))
        received = websocket.receive_json()
        assert received["type"] == "LOCATION_UPDATE"
        assert received["data"]["latitude"] == 12.9716
