from sqlmodel import Session, desc, select

from .models import CommandLog


def list_command_logs(session: Session, limit: int = 50) -> list[dict[str, str | int | None]]:
    logs = session.exec(
        select(CommandLog).order_by(desc(CommandLog.timestamp)).limit(limit)
    ).all()
    return [
        {
            "id": log.id,
            "timestamp": log.timestamp.isoformat(),
            "source": log.source,
            "user_id": log.user_id,
            "command_text": log.command_text,
            "parsed_intent": log.parsed_intent,
            "risk_level": log.risk_level,
            "status": log.status,
            "result_summary": log.result_summary,
        }
        for log in logs
    ]

