from app.core.config import settings


def test_provider_and_vehicle_management(client, admin_token):
    """Scenario 18: Provider and vehicle registration and management"""
    # 1. Register new vehicle via Admin
    new_veh = {
        "registration_number": "KA-01-EA-5555",
        "make": "Force Motors",
        "model": "Traveller T1",
        "year": 2024,
        "vehicle_type_id": 1,  # ALS
        "passenger_capacity": 2,
        "vin": "VIN555512345678"
    }
    create_res = client.post(
        f"{settings.API_V1_STR}/vehicles",
        json=new_veh,
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert create_res.status_code == 201
    veh_data = create_res.json()
    assert veh_data["registration_number"] == "KA-01-EA-5555"
    assert veh_data["availability_status"] == "AVAILABLE"
    veh_id = veh_data["id"]

    # 2. Update availability status to MAINTENANCE
    patch_res = client.patch(
        f"{settings.API_V1_STR}/vehicles/{veh_id}/availability?availability_status=OFFLINE",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["availability_status"] == "OFFLINE"

    # 3. List providers
    prov_res = client.get(
        f"{settings.API_V1_STR}/providers",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert prov_res.status_code == 200
    assert len(prov_res.json()) >= 1
