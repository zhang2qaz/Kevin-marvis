import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from sqlmodel import Session

from .models import Confirmation


def generate_confirmation_code() -> str:
    return f"{secrets.randbelow(1_000_000):06d}"


def hash_confirmation_code(code: str) -> str:
    return hashlib.sha256(code.encode("utf-8")).hexdigest()


def create_confirmation(session: Session, command_id: int) -> tuple[Confirmation, str]:
    code = generate_confirmation_code()
    confirmation = Confirmation(
        command_id=command_id,
        code_hash=hash_confirmation_code(code),
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
        status="pending",
    )
    session.add(confirmation)
    session.commit()
    session.refresh(confirmation)
    return confirmation, code


def confirm_code(
    session: Session,
    confirmation_id: str,
    code: str,
) -> tuple[bool, Confirmation | None, str]:
    try:
        resolved_id = int(confirmation_id)
    except (TypeError, ValueError):
        return False, None, "确认记录不存在。"

    confirmation = session.get(Confirmation, resolved_id)
    if confirmation is None:
        return False, None, "确认记录不存在。"

    if confirmation.status == "confirmed":
        return True, confirmation, "确认已通过。MVP 当前仍为 dry-run，不会执行真实高风险动作。"

    now = datetime.now(timezone.utc)
    expires_at = confirmation.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < now:
        confirmation.status = "expired"
        session.add(confirmation)
        session.commit()
        return False, confirmation, "确认码已过期。"

    if confirmation.code_hash != hash_confirmation_code(code):
        return False, confirmation, "确认码不正确。"

    confirmation.status = "confirmed"
    confirmation.confirmed_at = now
    session.add(confirmation)
    session.commit()
    session.refresh(confirmation)
    return True, confirmation, "确认已通过。MVP 当前仍为 dry-run，不会执行真实高风险动作。"

