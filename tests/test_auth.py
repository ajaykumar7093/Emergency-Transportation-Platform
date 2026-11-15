from app.core.config import settings


def test_user_registration_and_authentication(client):
    """Scenario 1: User registration and authentication"""
    # 1. Register a new citizen user
    reg_payload = {
        "email": "new.requester@example.com",
        "password": "SecurePassword123!",
        "full_name": "Alice Walker",
        "phone_number": "+91 9123456789",
        "role": "user",
        "address": "42 Richmond Road, Bangalore"
    }
    reg_res = client.post(f"{settings.API_V1_STR}/auth/register", json=reg_payload)
    assert reg_res.status_code == 201
    reg_data = reg_res.json()
    assert reg_data["email"] == "new.requester@example.com"
    assert reg_data["full_name"] == "Alice Walker"

    # 2. Authenticate with registered credentials
    login_res = client.post(
        f"{settings.API_V1_STR}/auth/login",
        json={"email": "new.requester@example.com", "password": "SecurePassword123!"}
    )
    assert login_res.status_code == 200
    token_data = login_res.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"
    assert "user" in token_data["roles"]

    # 3. Fetch authenticated profile
    me_res = client.get(
        f"{settings.API_V1_STR}/auth/me",
        headers={"Authorization": f"Bearer {token_data['access_token']}"}
    )
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "new.requester@example.com"


def test_invalid_login_attempts(client):
    """Scenario 2: Invalid login attempts"""
    # Wrong password
    bad_pwd_res = client.post(
        f"{settings.API_V1_STR}/auth/login",
        json={"email": "admin@emergency.org", "password": "WrongPassword999!"}
    )
    assert bad_pwd_res.status_code == 401
    assert "Incorrect email or password" in bad_pwd_res.json()["detail"]

    # Non-existent email
    bad_email_res = client.post(
        f"{settings.API_V1_STR}/auth/login",
        json={"email": "ghost.user@doesnotexist.com", "password": "SomePassword123"}
    )
    assert bad_email_res.status_code == 401


def test_unauthorized_dashboard_access(client, user_token):
    """Scenario 13: Unauthorized dashboard access protection"""
    # A standard user attempting to access dispatcher allocation API
    unauth_res = client.get(
        f"{settings.API_V1_STR}/allocations/1/recommendations",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert unauth_res.status_code == 403
    assert "Access denied" in unauth_res.json()["detail"]

    # Attempting to access admin analytics overview without dispatcher/admin role
    analytics_res = client.get(
        f"{settings.API_V1_STR}/analytics/overview",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert analytics_res.status_code == 403
