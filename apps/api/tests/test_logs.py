from fastapi.testclient import TestClient

from src.main import app


def test_logs_include_recent_command():
    with TestClient(app) as client:
        client.post(
            "/api/command",
            json={"command": "家里现在怎么样", "source": "test", "user_id": "kevin"},
        )
        response = client.get("/api/logs")

    body = response.json()
    logs = body["data"]["command_logs"]

    assert body["ok"] is True
    assert logs
    assert any(log["parsed_intent"] == "home_status" for log in logs)


def test_settings_excludes_secrets():
    with TestClient(app) as client:
        response = client.get("/api/settings")

    body = response.json()
    serialized = response.text

    assert body["ok"] is True
    assert "OPENAI_API_KEY" not in serialized
    assert "HOME_ASSISTANT_TOKEN" not in serialized
    assert "command_secret" not in serialized

