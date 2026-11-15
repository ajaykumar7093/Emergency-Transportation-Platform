from app.core.config import settings
from app.models.vehicle import Vehicle


def test_multiple_eligible_vehicles_ranking(client, dispatcher_token, user_token):
    """Scenario 6: Multiple eligible vehicles ranked by multi-criteria algorithm"""
    # Create emergency request near MG Road
    res = client.post(
        f"{settings.API_V1_STR}/emergencies",
        json={
            "category_id": 1,  # Cardiac (CRITICAL)
            "caller_name": "Ranking Test",
            "caller_phone": "+91 9876543210",
            "pickup_address": "MG Road Metro Station",
            "pickup_latitude": 12.9750,
            "pickup_longitude": 77.5950,
            "passenger_count": 1
        },
        headers={"Authorization": f"Bearer {user_token}"}
    )
    emg_id = res.json()["id"]

    # Request recommendations
    rec_res = client.get(
        f"{settings.API_V1_STR}/allocations/{emg_id}/recommendations",
        headers={"Authorization": f"Bearer {dispatcher_token}"}
    )
    assert rec_res.status_code == 200
    rec_data = rec_res.json()
    
    # Verify recommended vehicle
    assert rec_data["recommended_vehicle"] is not None
    top_veh = rec_data["recommended_vehicle"]
    assert top_veh["final_score"] > 0
    assert top_veh["time_score"] > 0
    assert top_veh["capability_score"] > 0
    assert "KA-01-EA-" in top_veh["registration_number"]
    assert "satisfying all CRITICAL" in rec_data["explanation"]


def test_vehicle_capacity_mismatch(client, dispatcher_token, user_token):
    """Scenario 8: Vehicle capacity mismatch disqualifies small vehicles"""
    # Emergency with 5 passengers (e.g. family car collision)
    res = client.post(
        f"{settings.API_V1_STR}/emergencies",
        json={
            "category_id": 2,
            "caller_name": "Multi Patient Call",
            "caller_phone": "+91 9876543210",
            "pickup_address": "Highway 44",
            "pickup_latitude": 12.9716,
            "pickup_longitude": 77.5946,
            "passenger_count": 5  # Higher than standard 1-2 capacity
        },
        headers={"Authorization": f"Bearer {user_token}"}
    )
    emg_id = res.json()["id"]

    rec_res = client.get(
        f"{settings.API_V1_STR}/allocations/{emg_id}/recommendations",
        headers={"Authorization": f"Bearer {dispatcher_token}"}
    )
    rec_data = rec_res.json()
    # Standard 1 or 2 passenger capacity ambulances must be ineligible
    assert rec_data["recommended_vehicle"] is None
    assert "No currently eligible vehicles found" in rec_data["explanation"]


def test_duplicate_vehicle_assignment_prevention(client, dispatcher_token, user_token):
    """Scenario 10: Concurrency protection preventing double-booking the same vehicle"""
    # Emergency A
    res_a = client.post(
        f"{settings.API_V1_STR}/emergencies",
        json={
            "category_id": 1,
            "caller_name": "Emergency Alpha",
            "caller_phone": "+91 9876543210",
            "pickup_address": "Location A",
            "pickup_latitude": 12.9716,
            "pickup_longitude": 77.5946
        },
        headers={"Authorization": f"Bearer {user_token}"}
    )
    emg_a_id = res_a.json()["id"]

    # Emergency B
    res_b = client.post(
        f"{settings.API_V1_STR}/emergencies",
        json={
            "category_id": 1,
            "caller_name": "Emergency Beta",
            "caller_phone": "+91 9876543210",
            "pickup_address": "Location B",
            "pickup_latitude": 12.9720,
            "pickup_longitude": 77.5950
        },
        headers={"Authorization": f"Bearer {user_token}"}
    )
    emg_b_id = res_b.json()["id"]

    # Assign Vehicle 1 to Emergency A
    assign_a = client.post(
        f"{settings.API_V1_STR}/allocations/assign",
        json={"emergency_id": emg_a_id, "vehicle_id": 1, "is_dispatcher_override": False},
        headers={"Authorization": f"Bearer {dispatcher_token}"}
    )
    assert assign_a.status_code == 200

    # Attempt to assign the SAME Vehicle 1 to Emergency B
    assign_b = client.post(
        f"{settings.API_V1_STR}/allocations/assign",
        json={"emergency_id": emg_b_id, "vehicle_id": 1, "is_dispatcher_override": False},
        headers={"Authorization": f"Bearer {dispatcher_token}"}
    )
    # Must be rejected with 409 Conflict
    assert assign_b.status_code == 409
    assert "is already actively assigned" in assign_b.json()["detail"]


def test_no_available_vehicles_scenario(client, dispatcher_token, user_token, db_session):
    """Scenario 5: When all vehicles are offline or unavailable"""
    # Temporarily set all vehicles to OFFLINE
    vehicles = db_session.query(Vehicle).all()
    old_statuses = {v.id: v.availability_status for v in vehicles}
    for v in vehicles:
        v.availability_status = "OFFLINE"
    db_session.commit()

    try:
        emg_res = client.post(
            f"{settings.API_V1_STR}/emergencies",
            json={
                "category_id": 1,
                "caller_name": "Offline Fleet Test",
                "caller_phone": "+91 9876543210",
                "pickup_address": "Test location",
                "pickup_latitude": 12.9716,
                "pickup_longitude": 77.5946
            },
            headers={"Authorization": f"Bearer {user_token}"}
        )
        emg_id = emg_res.json()["id"]

        rec_res = client.get(
            f"{settings.API_V1_STR}/allocations/{emg_id}/recommendations",
            headers={"Authorization": f"Bearer {dispatcher_token}"}
        )
        assert rec_res.status_code == 200
        assert rec_res.json()["recommended_vehicle"] is None
        assert "No currently eligible vehicles found" in rec_res.json()["explanation"]
    finally:
        # Restore vehicle statuses
        for v in vehicles:
            v.availability_status = old_statuses[v.id]
        db_session.commit()
