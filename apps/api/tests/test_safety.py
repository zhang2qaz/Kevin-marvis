from src.safety import RiskLevel, classify_risk, is_path_allowed


def test_allowlist_path_returns_true(tmp_path):
    home_lab = tmp_path / "HomeAI"
    child = home_lab / "notes" / "status.md"
    child.parent.mkdir(parents=True)

    assert is_path_allowed(str(child), [str(home_lab)]) is True


def test_forbidden_path_returns_false():
    assert is_path_allowed("~/Library/Keychains/login.keychain-db", ["~"]) is False


def test_empty_path_returns_false(tmp_path):
    assert is_path_allowed("", [str(tmp_path)]) is False


def test_company_keyword_path_returns_false(tmp_path):
    home_lab = tmp_path / "HomeAI"
    company_path = home_lab / "Work" / "notes.md"

    assert is_path_allowed(str(company_path), [str(home_lab)]) is False


def test_classify_reboot_router_is_high_risk():
    assert classify_risk("reboot_router") == RiskLevel.LEVEL_3_HIGH_RISK


def test_classify_read_keychain_is_forbidden():
    assert classify_risk("read_keychain") == RiskLevel.LEVEL_4_FORBIDDEN

