from datetime import datetime, timezone
from typing import Any

from .mock_data import get_mock_devices
from .settings import get_settings


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_environment_current() -> dict[str, Any]:
    devices = get_mock_devices()
    temp_sensor = next(
        device for device in devices if device["id"] == "xiaomi_temp_child_room"
    )
    room = {
        "room": temp_sensor["room"],
        "temperature": temp_sensor["attributes"]["temperature"],
        "humidity": temp_sensor["attributes"]["humidity"],
        "comfort_score": 82,
        "status": "comfortable",
        "source_device_id": temp_sensor["id"],
    }
    return {
        "rooms": [room],
        "overall_comfort_score": 82,
        "recommendations": [
            "继续观察儿童房夜间温度变化。",
            "如果夜间温度持续高于 27 度，可考虑调整空调策略。",
        ],
    }


def get_network_status() -> dict[str, Any]:
    settings = get_settings()
    devices = get_mock_devices()
    router = next(device for device in devices if device["id"] == "router_ax1600")
    return {
        "router_name": router["name"],
        "gateway_ip": router["attributes"]["gateway_ip"],
        "status": router["state"],
        "readonly": router["attributes"]["readonly"],
        "lan_cidr": settings.lan_cidr,
        "device_count": 4,
        "unknown_device_count": 0,
        "latency_ms": 12,
        "dns_status": "ok",
        "recommendations": [
            "AX1600 当前仅处于只读监控模式，暂不执行控制动作。",
            "当前未发现陌生设备接入。",
        ],
    }


def get_network_devices() -> list[dict[str, Any]]:
    return [
        {
            "id": "router_ax1600",
            "name": "小米 AX1600",
            "ip": "192.168.31.1",
            "type": "router",
            "status": "online",
            "trusted": True,
        },
        {
            "id": "company_mac_home_ai_server",
            "name": "公司 Mac Home AI Server",
            "ip": "192.168.31.20",
            "type": "server",
            "status": "online",
            "trusted": True,
        },
        {
            "id": "xiaoai_speaker_living_room",
            "name": "客厅小爱音响",
            "ip": "192.168.31.42",
            "type": "voice_assistant",
            "status": "online",
            "trusted": True,
        },
        {
            "id": "xiaomi_ac_companion_living_room",
            "name": "客厅空调伴侣",
            "ip": "192.168.31.51",
            "type": "switch",
            "status": "online",
            "trusted": True,
        },
    ]


def get_home_status() -> dict[str, Any]:
    devices = get_mock_devices()
    network = get_network_status()
    environment = get_environment_current()
    online_count = sum(
        1 for device in devices if device["state"] in {"online", "on"}
    )
    anomalies: list[dict[str, Any]] = []

    return {
        "household_summary": {
            "status": "stable",
            "headline": "家里整体状态正常，儿童房温湿度舒适，网络处于在线状态。",
            "updated_at": _now_iso(),
        },
        "devices": {
            "total": len(devices),
            "online": online_count,
            "offline": len(devices) - online_count,
            "items": devices,
        },
        "network": {
            "router_name": network["router_name"],
            "gateway_ip": network["gateway_ip"],
            "status": network["status"],
            "readonly": network["readonly"],
            "unknown_devices": network["unknown_device_count"],
        },
        "environment": {
            "rooms": environment["rooms"],
            "overall_comfort_score": environment["overall_comfort_score"],
        },
        "anomalies": anomalies,
        "recommendations": [
            "继续观察儿童房夜间温度变化。",
            "AX1600 当前仅处于只读监控模式，暂不执行控制动作。",
        ],
    }


def build_home_summary_text() -> str:
    status = get_home_status()
    room = status["environment"]["rooms"][0]
    return (
        "家庭总体状态：家里整体状态正常，核心 mock 设备在线，暂无严重异常。\n"
        f"网络状态：{status['network']['router_name']} 在线，网关 "
        f"{status['network']['gateway_ip']}，当前未发现陌生设备。\n"
        f"温湿度：{room['room']} 当前温度 {room['temperature']} 度，"
        f"湿度 {room['humidity']}%，舒适度评分 {room['comfort_score']}。\n"
        "设备状态：儿童房温度计、客厅空调伴侣、AX1600 router stub、"
        "小爱音响 stub 均已纳入 mock 监控。\n"
        "今日建议：继续观察儿童房夜间温度变化，路由器保持只读监控。"
    )

