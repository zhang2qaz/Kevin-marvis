from dataclasses import dataclass

from .safety import RiskLevel


@dataclass(frozen=True)
class ParsedCommand:
    command: str
    intent: str
    risk_level: RiskLevel


def parse_command(command: str) -> ParsedCommand:
    text = (command or "").strip()
    normalized = text.lower()

    rules: list[tuple[list[str], str, RiskLevel]] = [
        (["家里现在怎么样", "家里怎么样", "家庭状态"], "home_status", RiskLevel.LEVEL_0_READ_ONLY),
        (["有什么异常", "家里异常"], "home_anomalies", RiskLevel.LEVEL_0_READ_ONLY),
        (["最近一周网络", "一周网络"], "network_report", RiskLevel.LEVEL_0_READ_ONLY),
        (["扫描", "在线设备"], "network_devices", RiskLevel.LEVEL_0_READ_ONLY),
        (["陌生设备"], "unknown_devices", RiskLevel.LEVEL_0_READ_ONLY),
        (["ax1600", "路由器状态"], "router_status", RiskLevel.LEVEL_0_READ_ONLY),
        (["孩子房间温度", "儿童房温度"], "child_room_temperature", RiskLevel.LEVEL_0_READ_ONLY),
        (["24 小时温度", "24小时温度"], "environment_history", RiskLevel.LEVEL_0_READ_ONLY),
        (["空调开了多久"], "ac_status", RiskLevel.LEVEL_0_READ_ONLY),
        (["异常耗电", "耗电"], "energy_anomaly", RiskLevel.LEVEL_0_READ_ONLY),
        (["家庭日报"], "generate_daily_report", RiskLevel.LEVEL_1_LOW_RISK),
        (["家庭周报"], "generate_weekly_report", RiskLevel.LEVEL_1_LOW_RISK),
        (["网络运维报告"], "generate_network_report", RiskLevel.LEVEL_1_LOW_RISK),
        (["展厅讲解稿"], "generate_showroom_script", RiskLevel.LEVEL_1_LOW_RISK),
        (["产品化还缺什么", "产品化"], "product_opportunities", RiskLevel.LEVEL_0_READ_ONLY),
        (["记录一个产品假设", "产品假设"], "record_product_hypothesis", RiskLevel.LEVEL_1_LOW_RISK),
        (["调到 24", "调到24", "空调调到"], "set_ac_temperature", RiskLevel.LEVEL_2_MEDIUM_RISK),
        (["重启路由器"], "reboot_router", RiskLevel.LEVEL_3_HIGH_RISK),
        (["关闭儿童设备网络", "儿童设备网络"], "disable_child_network", RiskLevel.LEVEL_3_HIGH_RISK),
        (["发到微信", "发送到微信"], "send_home_status_to_wechat", RiskLevel.LEVEL_3_HIGH_RISK),
    ]

    for keywords, intent, risk_level in rules:
        if any(keyword.lower() in normalized for keyword in keywords):
            return ParsedCommand(command=text, intent=intent, risk_level=risk_level)

    return ParsedCommand(
        command=text,
        intent="unknown",
        risk_level=RiskLevel.LEVEL_0_READ_ONLY,
    )

