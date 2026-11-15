from app.core.config import settings


def test_dashboard_analytics_accuracy(client, dispatcher_token):
    """Scenario 17: Dashboard analytics metrics reflect persistent database queries"""
    res = client.get(
        f"{settings.API_V1_STR}/analytics/overview",
        headers={"Authorization": f"Bearer {dispatcher_token}"}
    )
    assert res.status_code == 200
    data = res.json()
    metrics = data["metrics"]
    
    assert "total_emergency_requests" in metrics
    assert "active_emergencies" in metrics
    assert "available_vehicles" in metrics
    assert "vehicle_utilization_rate_percent" in metrics
    assert isinstance(metrics["average_response_time_minutes"], (int, float))

    assert "category_distribution" in data
    assert len(data["category_distribution"]) > 0

    assert "priority_distribution" in data
    assert len(data["priority_distribution"]) > 0


def test_analytics_csv_export(client, dispatcher_token):
    """Test CSV incident export functionality"""
    res = client.get(
        f"{settings.API_V1_STR}/analytics/export/csv",
        headers={"Authorization": f"Bearer {dispatcher_token}"}
    )
    assert res.status_code == 200
    assert "text/csv" in res.headers["content-type"]
    assert "Tracking Code,Status,Category,Priority" in res.text
