from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATA_DIR = REPO_ROOT / "data"
StringList = list[str] | str


class Settings(BaseSettings):
    app_name: str = "KevinHomeAIOS"
    app_env: str = "local"
    app_host: str = "127.0.0.1"
    app_port: int = 8765
    app_version: str = "0.1.0"

    data_dir: Path = DEFAULT_DATA_DIR
    database_url: str = f"sqlite:///{DEFAULT_DATA_DIR / 'kevin_home_ai_os.db'}"

    deployment_target: str = "company_mac_home_lab"
    allowlist_dirs: StringList = Field(
        default_factory=lambda: ["/Users/kevin/HomeAI", "/Users/kevin/KevinHomeLab"]
    )
    block_company_dirs: bool = True

    home_assistant_mock: bool = True
    home_assistant_url: str = "http://homeassistant.local:8123"
    home_assistant_token: str = ""

    router_type: str = "ax1600_stub"
    router_host: str = "192.168.31.1"
    router_readonly: bool = True
    lan_cidr: str = "192.168.31.0/24"

    llm_provider: str = "none"
    llm_summary_enabled: bool = False

    enable_high_risk_actions: bool = False
    enable_router_reboot: bool = False
    enable_device_network_control: bool = False
    enable_home_assistant_write: bool = False

    user_allowlist: StringList = Field(default_factory=lambda: ["kevin"])
    confirmation_required: bool = True

    model_config = SettingsConfigDict(
        env_file=(REPO_ROOT / ".env", ".env"),
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        case_sensitive=False,
        extra="ignore",
    )

    @field_validator("allowlist_dirs", "user_allowlist", mode="before")
    @classmethod
    def parse_semicolon_list(cls, value: object) -> list[str]:
        if value is None:
            return []
        if isinstance(value, str):
            separators = ";" if ";" in value else ","
            return [item.strip() for item in value.split(separators) if item.strip()]
        if isinstance(value, (list, tuple, set)):
            return [str(item).strip() for item in value if str(item).strip()]
        return [str(value).strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
