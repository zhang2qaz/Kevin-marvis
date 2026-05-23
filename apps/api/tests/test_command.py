from fastapi.testclient import TestClient

from src.main import app


def test_command_home_status_returns_rule_based_chinese_summary():
    with TestClient(app) as client:
        response = client.post(
            "/api/command",
            json={"command": "家里现在怎么样", "source": "test", "user_id": "kevin"},
        )

    body = response.json()
    data = body["data"]

    assert body["ok"] is True
    assert data["intent"] == "home_status"
    assert "家里" in data["response_text"]
    assert "网络" in data["response_text"]
    assert "儿童房" in data["response_text"]


def test_command_reboot_router_requires_confirmation():
    with TestClient(app) as client:
        response = client.post(
            "/api/command",
            json={"command": "重启路由器", "source": "test", "user_id": "kevin"},
        )

    body = response.json()
    data = body["data"]

    assert body["ok"] is True
    assert data["confirmation_required"] is True
    assert data["risk_level"] == "LEVEL_3_HIGH_RISK"
    assert data["confirmation_id"]
    assert data["confirmation_code_for_dev_only"]

