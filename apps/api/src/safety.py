from enum import Enum
from pathlib import Path


class RiskLevel(str, Enum):
    LEVEL_0_READ_ONLY = "LEVEL_0_READ_ONLY"
    LEVEL_1_LOW_RISK = "LEVEL_1_LOW_RISK"
    LEVEL_2_MEDIUM_RISK = "LEVEL_2_MEDIUM_RISK"
    LEVEL_3_HIGH_RISK = "LEVEL_3_HIGH_RISK"
    LEVEL_4_FORBIDDEN = "LEVEL_4_FORBIDDEN"


FORBIDDEN_PATHS = [
    "~/Library/Keychains",
    "~/.ssh",
    "~/Library/Application Support/Google/Chrome",
    "~/Library/Application Support/Firefox",
    "~/Library/Application Support/com.tencent.xinWeChat",
    "~/Library/Containers",
    "~/Library/Mail",
    "/System",
    "/Library/Keychains",
]

COMPANY_SENSITIVE_KEYWORDS = [
    "Company",
    "Work",
    "Corporate",
    "MDM",
    "VPN",
]


def _resolve_path(path: str) -> Path | None:
    if not path or not path.strip():
        return None
    try:
        return Path(path).expanduser().resolve(strict=False)
    except (OSError, RuntimeError):
        return None


def _is_relative_to(path: Path, base: Path) -> bool:
    try:
        path.relative_to(base)
        return True
    except ValueError:
        return False


def is_path_allowed(
    path: str,
    allowlist_dirs: list[str],
    block_company_dirs: bool = True,
) -> bool:
    resolved_path = _resolve_path(path)
    if resolved_path is None or not allowlist_dirs:
        return False

    forbidden_paths = [
        forbidden
        for item in FORBIDDEN_PATHS
        if (forbidden := _resolve_path(item)) is not None
    ]
    if any(
        resolved_path == forbidden or _is_relative_to(resolved_path, forbidden)
        for forbidden in forbidden_paths
    ):
        return False

    if block_company_dirs:
        normalized = str(resolved_path).lower()
        if any(keyword.lower() in normalized for keyword in COMPANY_SENSITIVE_KEYWORDS):
            return False

    allowed_roots = [
        allowed
        for item in allowlist_dirs
        if (allowed := _resolve_path(item)) is not None
    ]
    return any(
        resolved_path == allowed_root or _is_relative_to(resolved_path, allowed_root)
        for allowed_root in allowed_roots
    )


def classify_risk(action: str) -> RiskLevel:
    normalized = (action or "").strip().lower()
    risk_map = {
        "read_status": RiskLevel.LEVEL_0_READ_ONLY,
        "generate_report": RiskLevel.LEVEL_1_LOW_RISK,
        "control_device": RiskLevel.LEVEL_2_MEDIUM_RISK,
        "reboot_router": RiskLevel.LEVEL_3_HIGH_RISK,
        "read_keychain": RiskLevel.LEVEL_4_FORBIDDEN,
        "read_passwords": RiskLevel.LEVEL_4_FORBIDDEN,
        "scan_public_ip": RiskLevel.LEVEL_4_FORBIDDEN,
    }
    return risk_map.get(normalized, RiskLevel.LEVEL_2_MEDIUM_RISK)

