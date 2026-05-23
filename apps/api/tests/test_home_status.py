from fastapi.testclient import TestClient

from src.main import app


def test_home_status_contains_required_sections():
    with TestClient(app) as client:
        response = client.get("/api/home/status")

    assert response.status_code == 200
    body = response.json()
    data = body["data"]

    assert body["ok"] is True
    assert "household_summary" in data
    assert data["devices"]["total"] >= 5
    child_room = next(
        room for room in data["environment"]["rooms"] if room["room"] == "儿童房"
    )
    assert child_room["temperature"] == 26.4


def test_devices_returns_mock_devices():
    with TestClient(app) as client:
        response = client.get("/api/devices")

    body = response.json()
    device_ids = {device["id"] for device in body["data"]["items"]}

    assert body["ok"] is True
    assert body["data"]["total"] >= 5
    assert "router_ax1600" in device_ids


def test_network_status_is_readonly_ax1600():
    with TestClient(app) as client:
        response = client.get("/api/network/status")

    data = response.json()["data"]

    assert "AX1600" in data["router_name"]
    assert data["readonly"] is True


def test_environment_current_contains_child_room_comfort():
    with TestClient(app) as client:
        response = client.get("/api/environment/current")

    data = response.json()["data"]
    child_room = next(room for room in data["rooms"] if room["room"] == "儿童房")

    assert "overall_comfort_score" in data
    assert child_room["comfort_score"] == 82

