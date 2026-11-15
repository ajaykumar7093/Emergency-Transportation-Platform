import concurrent.futures
from app.core.config import settings


def test_simultaneous_emergency_requests(client, user_token):
    """Scenario 9: Handling simultaneous emergency request submissions without conflicts"""
    def submit_request(index):
        payload = {
            "category_id": 1,
            "caller_name": f"Concurrent Caller {index}",
            "caller_phone": f"+91 9800000{index:03d}",
            "pickup_address": f"Location Point {index}",
            "pickup_latitude": 12.9716 + (index * 0.001),
            "pickup_longitude": 77.5946 + (index * 0.001),
            "passenger_count": 1
        }
        res = client.post(
            f"{settings.API_V1_STR}/emergencies",
            json=payload,
            headers={"Authorization": f"Bearer {user_token}"}
        )
        return res.status_code, res.json().get("tracking_code")

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(submit_request, i) for i in range(5)]
        results = [f.result() for f in futures]

    status_codes = [r[0] for r in results]
    tracking_codes = [r[1] for r in results]

    # All 5 requests must succeed
    assert all(code == 201 for code in status_codes)
    # All 5 tracking codes must be distinct
    assert len(set(tracking_codes)) == 5
