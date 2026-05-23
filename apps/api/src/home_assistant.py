from __future__ import annotations

import logging
from typing import Any

import httpx

from .settings import Settings, get_settings


logger = logging.getLogger("kevin_home_ai_os.home_assistant")


class HomeAssistantClient:
    def __init__(
        self,
        base_url: str,
        token: str,
        timeout: float = 5.0,
        mock_enabled: bool = True,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        self.mock_enabled = mock_enabled
        self.transport = transport
        self.last_error: str | None = None

    @classmethod
    def from_settings(cls, settings: Settings | None = None) -> "HomeAssistantClient":
        resolved = settings or get_settings()
        return cls(
            base_url=resolved.home_assistant_url,
            token=resolved.home_assistant_token,
            mock_enabled=resolved.home_assistant_mock,
        )

    def is_configured(self) -> bool:
        return bool(self.base_url and self.token and not self.mock_enabled)

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    def _client(self) -> httpx.Client:
        return httpx.Client(
            base_url=self.base_url,
            headers=self._headers(),
            timeout=self.timeout,
            transport=self.transport,
        )

    def _safe_error(self, exc: Exception) -> str:
        message = str(exc).replace(self.token, "[redacted]") if self.token else str(exc)
        return message[:300]

    def api_ping(self) -> bool:
        if not self.is_configured():
            self.last_error = None if self.mock_enabled else "Home Assistant URL or token is not configured."
            return False
        try:
            with self._client() as client:
                response = client.get("/api/")
                response.raise_for_status()
            self.last_error = None
            return True
        except Exception as exc:  # noqa: BLE001
            self.last_error = self._safe_error(exc)
            logger.warning("home_assistant_ping_failed: %s", self.last_error)
            return False

    def get_states(self) -> list[dict[str, Any]]:
        if not self.is_configured():
            return []
        try:
            with self._client() as client:
                response = client.get("/api/states")
                response.raise_for_status()
                data = response.json()
            self.last_error = None
            return data if isinstance(data, list) else []
        except Exception as exc:  # noqa: BLE001
            self.last_error = self._safe_error(exc)
            logger.warning("home_assistant_states_failed: %s", self.last_error)
            return []

    def get_state(self, entity_id: str) -> dict[str, Any] | None:
        if not self.is_configured():
            return None
        try:
            with self._client() as client:
                response = client.get(f"/api/states/{entity_id}")
                response.raise_for_status()
                data = response.json()
            self.last_error = None
            return data if isinstance(data, dict) else None
        except Exception as exc:  # noqa: BLE001
            self.last_error = self._safe_error(exc)
            logger.warning("home_assistant_state_failed: %s", self.last_error)
            return None

    def get_status(self) -> dict[str, Any]:
        configured = self.is_configured()
        if self.mock_enabled:
            return {
                "configured": bool(self.base_url),
                "mock_enabled": True,
                "reachable": False,
                "mode": "mock",
                "base_url": self.base_url,
                "entity_count": 0,
                "last_error": None,
            }
        if not configured:
            return {
                "configured": False,
                "mock_enabled": False,
                "reachable": False,
                "mode": "fallback_mock",
                "base_url": self.base_url,
                "entity_count": 0,
                "last_error": "Home Assistant URL or token is not configured.",
            }

        reachable = self.api_ping()
        states = self.get_states() if reachable else []
        return {
            "configured": True,
            "mock_enabled": False,
            "reachable": reachable,
            "mode": "real_readonly" if reachable else "fallback_mock",
            "base_url": self.base_url,
            "entity_count": len(states),
            "last_error": self.last_error,
        }


def get_home_assistant_client() -> HomeAssistantClient:
    return HomeAssistantClient.from_settings()

