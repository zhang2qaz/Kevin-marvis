from datetime import datetime, timezone
from typing import Any

from .home_status import get_environment_current, get_home_status, get_network_status


GENERATED_REPORTS: list[dict[str, Any]] = []


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def generate_report(report_type: str) -> dict[str, Any]:
    normalized_type = (report_type or "daily").strip().lower()
    if normalized_type not in {"daily", "network", "environment"}:
        normalized_type = "daily"

    status = get_home_status()
    network = get_network_status()
    environment = get_environment_current()
    room = environment["rooms"][0]

    if normalized_type == "network":
        title = "家庭网络运维报告"
        content = (
            "# 家庭网络运维报告\n\n"
            "## 今日结论\n"
            "AX1600 当前在线，处于只读监控模式，未发现陌生设备。\n\n"
            "## 网络状态\n"
            f"网关 {network['gateway_ip']}，DNS 状态 {network['dns_status']}，"
            f"延迟 {network['latency_ms']}ms。\n\n"
            "## AI 建议\n"
            "继续保持只读监控，后续接入真实网络扫描前需要明确安全边界。"
        )
    elif normalized_type == "environment":
        title = "家庭环境舒适度报告"
        content = (
            "# 家庭环境舒适度报告\n\n"
            "## 今日结论\n"
            f"{room['room']} 当前舒适度良好。\n\n"
            "## 环境舒适度\n"
            f"温度 {room['temperature']} 度，湿度 {room['humidity']}%，"
            f"舒适度评分 {room['comfort_score']}。\n\n"
            "## AI 建议\n"
            "继续观察夜间温度变化，后续可结合空调功耗做节能建议。"
        )
    else:
        title = "家庭日报"
        content = (
            "# 家庭日报\n\n"
            "## 今日结论\n"
            "家里整体状态稳定，网络在线，儿童房温湿度舒适，暂无设备异常。\n\n"
            "## 当前家庭状态\n"
            f"{status['household_summary']['headline']}\n\n"
            "## 网络状态\n"
            f"{network['router_name']} 在线，网关 {network['gateway_ip']}，"
            f"未知设备 {network['unknown_device_count']} 个，DNS 状态 {network['dns_status']}。\n\n"
            "## 环境舒适度\n"
            f"{room['room']} 当前温度 {room['temperature']} 度，湿度 {room['humidity']}%，"
            f"舒适度评分 {room['comfort_score']}。\n\n"
            "## 设备异常\n"
            "当前未发现需要立即处理的设备异常。\n\n"
            "## AI 建议\n"
            "继续观察儿童房夜间温度变化，AX1600 保持只读监控模式。\n\n"
            "## 明日关注点\n"
            "关注空调伴侣功耗变化，以及是否出现陌生设备接入。"
        )

    report = {
        "type": normalized_type,
        "title": title,
        "content": content,
        "generated_at": _now_iso(),
        "source": "template",
    }
    GENERATED_REPORTS.append(report)
    return report


def list_reports() -> list[dict[str, Any]]:
    return list(GENERATED_REPORTS)

