from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class HomeEvent(SQLModel, table=True):
    __tablename__ = "home_events"

    id: int | None = Field(default=None, primary_key=True)
    timestamp: datetime = Field(default_factory=utc_now, index=True)
    event_type: str
    source: str
    room: str | None = None
    device_id: str | None = None
    severity: str = "info"
    title: str
    description: str | None = None
    metadata_json: str = "{}"


class DeviceSnapshot(SQLModel, table=True):
    __tablename__ = "device_snapshots"

    id: int | None = Field(default=None, primary_key=True)
    timestamp: datetime = Field(default_factory=utc_now, index=True)
    device_id: str = Field(index=True)
    device_name: str
    room: str
    domain: str
    state: str
    attributes_json: str = "{}"


class NetworkSnapshot(SQLModel, table=True):
    __tablename__ = "network_snapshots"

    id: int | None = Field(default=None, primary_key=True)
    timestamp: datetime = Field(default_factory=utc_now, index=True)
    gateway_ip: str
    public_connectivity: str
    dns_status: str
    latency_ms: float | None = None
    packet_loss: float | None = None
    device_count: int = 0
    unknown_device_count: int = 0
    metadata_json: str = "{}"


class EnvironmentReading(SQLModel, table=True):
    __tablename__ = "environment_readings"

    id: int | None = Field(default=None, primary_key=True)
    timestamp: datetime = Field(default_factory=utc_now, index=True)
    room: str
    temperature: float
    humidity: float
    comfort_score: float | None = None
    source_device_id: str


class CommandLog(SQLModel, table=True):
    __tablename__ = "command_logs"

    id: int | None = Field(default=None, primary_key=True)
    timestamp: datetime = Field(default_factory=utc_now, index=True)
    source: str
    user_id: str
    command_text: str
    parsed_intent: str | None = None
    risk_level: str
    status: str
    result_summary: str | None = None


class Confirmation(SQLModel, table=True):
    __tablename__ = "confirmations"

    id: int | None = Field(default=None, primary_key=True)
    timestamp: datetime = Field(default_factory=utc_now, index=True)
    command_id: int
    code_hash: str
    expires_at: datetime
    confirmed_at: datetime | None = None
    status: str

