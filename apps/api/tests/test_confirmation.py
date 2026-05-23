from fastapi.testclient import TestClient

from src.main import app


def test_confirm_high_risk_command_with_dev_code():
    with TestClient(app) as client:
        command_response = client.post(
            "/api/command",
            json={"command": "重启路由器", "source": "test", "user_id": "kevin"},
        )
        command_data = command_response.json()["data"]

        confirm_response = client.post(
            "/api/confirm",
            json={
                "confirmation_id": command_data["confirmation_id"],
                "code": command_data["confirmation_code_for_dev_only"],
            },
        )

    body = confirm_response.json()

    assert body["ok"] is True
    assert body["data"]["confirmed"] is True
    assert body["data"]["status"] == "confirmed"

