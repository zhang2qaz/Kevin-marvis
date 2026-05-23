from fastapi.testclient import TestClient

from src.main import app


def test_generate_daily_report_returns_template_content():
    with TestClient(app) as client:
        response = client.post("/api/reports/generate", json={"type": "daily"})

    body = response.json()
    content = body["data"]["content"]

    assert body["ok"] is True
    assert "家庭日报" in content
    assert "今日结论" in content
    assert "网络状态" in content
    assert body["data"]["source"] == "template"

