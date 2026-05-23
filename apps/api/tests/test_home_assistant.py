import httpx
from fastapi.testclient import TestClient

from src.home_assistant import HomeAssistantClient
from src.main import app


SAMPLE_ENTITIES = [
    {
        "entity_id": "sensor.child_room_temperature",
        "state": "26.4",
        "last_changed": "2026-05-23T00:00:00+00:00",
        "attributes": {
            "friendly_name": "儿童房温度",
            "device_class": "temperature",
            "unit_of_measurement": "°C",
        },
    },
    {
        "entity_id": "switch.living_room_ac_companion",
        "state": "on",
        "last_changed": "2026-05-23T00:00:00+00:00",
        "attributes": {"friendly_name": "客厅小米空调伴侣"},
    },
]


def test_home_assistant_client_mock_mode_does_not_call_network():
    client = HomeAssistantClient(
        base_url="http://homeassistant.local:8123",
        token="",
        mock_enabled=True,
    )

    status = client.get_status()

    assert status["mode"] == "mock"
    assert status["mock_enabled"] is True
    assert status["reachable"] is False


def test_home_assistant_client_unconfigured_real_mode_does_not_crash():
    client = HomeAssistantClient(
        base_url="http://homeassistant.local:8123",
        token="",
        mock_enabled=False,
    )

    status = client.get_status()

    assert status["configured"] is False
    assert status["reachable"] is False
    assert status["mode"] == "fallback_mock"


def test_home_assistant_client_real_call_with_mock_transport():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/":
            return httpx.Response(200, json={"message": "API running."})
        if request.url.path == "/api/states":
            return httpx.Response(200, json=SAMPLE_ENTITIES)
        return httpx.Response(404, json={"error": "not found"})

    client = HomeAssistantClient(
        base_url="http://ha.local:8123",
        token="test-token",
        mock_enabled=False,
        transport=httpx.MockTransport(handler),
    )

    status = client.get_status()
    states = client.get_states()

    assert status["reachable"] is True
    assert status["mode"] == "real_readonly"
    assert status["entity_count"] == 2
    assert len(states) == 2


def test_home_assistant_status_api_mock_mode_returns_ok():
    with TestClient(app) as client:
        response = client.get("/api/home-assistant/status")

    body = response.json()

    assert response.status_code == 200
    assert body["ok"] is True
    assert body["data"]["mode"] == "mock"


def test_home_assistant_entities_api_mock_mode_returns_ok():
    with TestClient(app) as client:
        response = client.get("/api/home-assistant/entities")

    body = response.json()

    assert response.status_code == 200
    assert body["ok"] is True
    assert body["data"]["mode"] == "mock"
    assert body["data"]["items"] == []


def test_home_assistant_mapped_devices_api_mock_mode_returns_ok():
    with TestClient(app) as client:
        response = client.get("/api/home-assistant/mapped-devices")

    body = response.json()

    assert response.status_code == 200
    assert body["ok"] is True
    assert body["data"]["mode"] == "mock"


def test_devices_api_still_returns_mock_devices_in_mock_mode():
    with TestClient(app) as client:
        response = client.get("/api/devices")

    body = response.json()

    assert body["ok"] is True
    assert body["data"]["total"] >= 5
    assert any(item["id"] == "router_ax1600" for item in body["data"]["items"])


def test_home_status_still_contains_mock_child_room_environment():
    with TestClient(app) as client:
        response = client.get("/api/home/status")

    body = response.json()
    child_room = next(
        room for room in body["data"]["environment"]["rooms"] if room["room"] == "儿童房"
    )

    assert body["ok"] is True
    assert child_room["temperature"] == 26.4
    assert child_room["humidity"] == 58


def test_settings_api_does_not_expose_home_assistant_token_text():
    with TestClient(app) as client:
        response = client.get("/api/settings")

    body = response.json()
    serialized = response.text

    assert body["ok"] is True
    assert "HOME_ASSISTANT_TOKEN" not in serialized
    assert body["data"]["home_assistant_token_present"] is False
