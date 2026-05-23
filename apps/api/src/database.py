from pathlib import Path

from sqlalchemy.engine import make_url
from sqlmodel import SQLModel, Session, create_engine

from . import models  # noqa: F401
from .settings import get_settings


def _ensure_sqlite_parent_dir(database_url: str) -> None:
    url = make_url(database_url)
    if not url.drivername.startswith("sqlite"):
        return
    if not url.database or url.database == ":memory:":
        return

    database_path = Path(url.database).expanduser()
    if not database_path.is_absolute():
        database_path = Path.cwd() / database_path
    database_path.parent.mkdir(parents=True, exist_ok=True)


def get_engine(database_url: str | None = None):
    resolved_url = database_url or get_settings().database_url
    connect_args = {"check_same_thread": False} if resolved_url.startswith("sqlite") else {}
    return create_engine(resolved_url, connect_args=connect_args)


def init_db(database_url: str | None = None):
    resolved_url = database_url or get_settings().database_url
    _ensure_sqlite_parent_dir(resolved_url)
    engine = get_engine(resolved_url)
    SQLModel.metadata.create_all(engine)
    return engine


def get_session():
    engine = get_engine()
    with Session(engine) as session:
        yield session
