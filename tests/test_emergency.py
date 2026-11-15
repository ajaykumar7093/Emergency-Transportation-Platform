from app.core.config import settings


def test_emergency_request_submission(client, user_token):
    """Scenario 3: Emergency request submission with complete details"""
    payload = {
        "category_id": 1,  # Cardiac Arrest
        "caller_name": "Sarah Connor",
        "caller_phone": "+91 9876543210",
        "patient_name": "John Connor",
        "patient_age": 35,
        "patient_gender": "Male",
        "patient_condition": "Sudden severe chest pain radiating to left arm",
        "passenger_count": 1,
        "pickup_address": "88 Brigade Road, Central Bangalore",
        "pickup_latitude": 12.9719,
        "pickup_longitude": 77.5937,
        "destination_address": "Fortis Hospital Cunningham Road"
    }
    res = client.post(
        f"{settings.API_V1_STR}/emergencies",
        json=payload,
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert res.status_code == 201
    data = res.json()
    assert data["tracking_code"].startswith("EMG-")
    assert data["current_status"] == "SUBMITTED"
    assert data["pickup_latitude"] == 12.9719
    assert data["category"]["name"] == "Cardiac Arrest / Heart Emergency"
    assert data["priority"]["code"] == "CRITICAL"


def test_missing_or_invalid_gps_coordinates(client, user_token):
    """Scenario 4: Missing GPS coordinates validation"""
    # Missing latitude & longitude
    invalid_payload = {
        "category_id": 1,
        "caller_name": "Test Caller",
        "caller_phone": "+91 9876543210",
        "pickup_address": "Unknown location without coordinates"
    }
    res = client.post(
        f"{settings.API_V1_STR}/emergencies",
        json=invalid_payload,
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert res.status_code == 422  # Unprocessable Entity (Pydantic validation failure)

    # Invalid latitude out of bounds (> 90.0)
    bad_coords_payload = {
        "category_id": 1,
        "caller_name": "Test Caller",
        "caller_phone": "+91 9876543210",
        "pickup_address": "North Pole Extreme",
        "pickup_latitude": 145.0,  # Invalid
        "pickup_longitude": 77.0
    }
    res2 = client.post(
        f"{settings.API_V1_STR}/emergencies",
        json=bad_coords_payload,
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert res2.status_code == 422


def test_emergency_cancellation(client, user_token):
    """Scenario 15: Emergency cancellation with audit reason"""
    # Create request
    create_res = client.post(
        f"{settings.API_V1_STR}/emergencies",
        json={
            "category_id": 2,
            "caller_name": "Cancellation Tester",
            "caller_phone": "+91 9876543210",
            "pickup_address": "MG Road",
            "pickup_latitude": 12.9716,
            "pickup_longitude": 77.5946
        },
        headers={"Authorization": f"Bearer {user_token}"}
    )
    emergency_id = create_res.json()["id"]

    # Cancel request
    cancel_res = client.post(
        f"{settings.API_V1_STR}/emergencies/{emergency_id}/cancel",
        json={"reason": "Patient arranged private vehicle transfer"},
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert cancel_res.status_code == 200
    assert cancel_res.json()["current_status"] == "CANCELLED"
    assert cancel_res.json()["cancellation_reason"] == "Cancelled: Patient arranged private vehicle transfer"


def test_trip_progression_and_completion(client, dispatcher_token, driver_token, user_token):
    """Scenario 16: Complete lifecycle from dispatch to trip completion"""
    # 1. Create emergency request
    emg_res = client.post(
        f"{settings.API_V1_STR}/emergencies",
        json={
            "category_id": 1,
            "caller_name": "Rapid Care",
            "caller_phone": "+91 9876543210",
            "pickup_address": "Indiranagar 100ft Road",
            "pickup_latitude": 12.9784,
            "pickup_longitude": 77.6408
        },
        headers={"Authorization": f"Bearer {user_token}"}
    )
    emg_id = emg_res.json()["id"]

    # 2. Pick an available vehicle dynamically
    veh_list = client.get(
        f"{settings.API_V1_STR}/vehicles?availability_status=AVAILABLE",
        headers={"Authorization": f"Bearer {dispatcher_token}"}
    ).json()
    assert len(veh_list) > 0, "At least one available vehicle required for test"
    chosen_vehicle_id = veh_list[0]["id"]

    # Dispatcher assigns vehicle
    assign_res = client.post(
        f"{settings.API_V1_STR}/allocations/assign",
        json={"emergency_id": emg_id, "vehicle_id": chosen_vehicle_id, "is_dispatcher_override": False},
        headers={"Authorization": f"Bearer {dispatcher_token}"}
    )
    assert assign_res.status_code == 200

    # 3. Step transitions
    steps = [
        "EN_ROUTE_TO_PICKUP",
        "ARRIVED_AT_PICKUP",
        "PATIENT_ONBOARD",
        "EN_ROUTE_TO_DESTINATION",
        "COMPLETED"
    ]
    for step in steps:
        update_res = client.patch(
            f"{settings.API_V1_STR}/emergencies/{emg_id}/status",
            json={"new_status": step, "notes": f"Test step {step}"},
            headers={"Authorization": f"Bearer {dispatcher_token}"}
        )
        assert update_res.status_code == 200
        assert update_res.json()["current_status"] == step

    # 4. Check vehicle is freed and available again after completion
    veh_res = client.get(f"{settings.API_V1_STR}/vehicles/{chosen_vehicle_id}", headers={"Authorization": f"Bearer {dispatcher_token}"})
    assert veh_res.json()["availability_status"] == "AVAILABLE"
