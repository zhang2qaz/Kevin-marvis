from fastapi.testclient import TestClient

from src.main import app


def test_health_check_returns_contract():
    with TestClient(app) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["error"] is None
    assert body["data"]["app_name"] == "KevinHomeAIOS"
    assert body["data"]["status"] == "healthy"
    assert body["data"]["mode"] == "mock"
    assert body["meta"]["request_id"]
    assert body["meta"]["timestamp"]

