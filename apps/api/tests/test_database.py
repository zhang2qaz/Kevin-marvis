from sqlalchemy import inspect

from src.database import init_db


def test_init_db_creates_schema(tmp_path):
    database_path = tmp_path / "kevin_home_ai_os.db"
    engine = init_db(f"sqlite:///{database_path}")

    assert database_path.exists()

    table_names = set(inspect(engine).get_table_names())
    assert {
        "home_events",
        "device_snapshots",
        "network_snapshots",
        "environment_readings",
        "command_logs",
        "confirmations",
    }.issubset(table_names)

