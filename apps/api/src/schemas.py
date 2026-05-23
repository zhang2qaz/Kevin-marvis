from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class ErrorBody(BaseModel):
    code: str
    message: str
    details: dict[str, Any] = Field(default_factory=dict)


class ResponseMeta(BaseModel):
    request_id: str
    timestamp: str


class ApiResponse(BaseModel):
    ok: bool
    data: Any | None
    error: ErrorBody | None
    meta: ResponseMeta


class CommandRequest(BaseModel):
    command: str
    source: str = "api"
    user_id: str = "kevin"


class ReportGenerateRequest(BaseModel):
    type: str = "daily"


class ConfirmRequest(BaseModel):
    confirmation_id: str
    code: str


class MemoryEventRequest(BaseModel):
    event_type: str
    title: str
    description: str | None = None


def create_response_meta() -> ResponseMeta:
    return ResponseMeta(
        request_id=str(uuid4()),
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


def success_response(data: Any) -> ApiResponse:
    return ApiResponse(ok=True, data=data, error=None, meta=create_response_meta())


def error_response(
    code: str,
    message: str,
    details: dict[str, Any] | None = None,
) -> ApiResponse:
    return ApiResponse(
        ok=False,
        data=None,
        error=ErrorBody(code=code, message=message, details=details or {}),
        meta=create_response_meta(),
    )
