import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


logger = logging.getLogger("kevin_home_ai_os.audit")


@dataclass(frozen=True)
class AuditEvent:
    event_id: str
    timestamp: datetime
    action: str
    source: str
    user_id: str | None = None
    risk_level: str | None = None
    status: str = "recorded"
    details: dict[str, Any] = field(default_factory=dict)


def create_audit_event(
    action: str,
    source: str,
    user_id: str | None = None,
    risk_level: str | None = None,
    status: str = "recorded",
    details: dict[str, Any] | None = None,
) -> AuditEvent:
    event = AuditEvent(
        event_id=str(uuid4()),
        timestamp=datetime.now(timezone.utc),
        action=action,
        source=source,
        user_id=user_id,
        risk_level=risk_level,
        status=status,
        details=details or {},
    )
    logger.info("audit_event", extra={"audit_event": event})
    return event

