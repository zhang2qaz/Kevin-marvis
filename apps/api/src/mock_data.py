from copy import deepcopy
from typing import Any


MOCK_DEVICES: list[dict[str, Any]] = [
    {
        "id": "xiaomi_temp_child_room",
        "name": "儿童房温度计",
        "room": "儿童房",
        "domain": "sensor",
        "state": "online",
        "attributes": {
            "temperature": 26.4,
            "humidity": 58,
            "battery": 87,
        },
    },
    {
        "id": "xiaomi_ac_companion_living_room",
        "name": "客厅空调伴侣",
        "room": "客厅",
        "domain": "switch",
        "state": "on",
        "attributes": {
            "power_w": 820,
            "energy_today_kwh": 3.2,
        },
    },
    {
        "id": "xiaomi_switch_living_room",
        "name": "客厅智能开关",
        "room": "客厅",
        "domain": "switch",
        "state": "off",
        "attributes": {
            "battery": 92,
        },
    },
    {
        "id": "router_ax1600",
        "name": "小米 AX1600",
        "room": "网络柜",
        "domain": "router",
        "state": "online",
        "attributes": {
            "gateway_ip": "192.168.31.1",
            "readonly": True,
        },
    },
    {
        "id": "xiaoai_speaker_living_room",
        "name": "客厅小爱音响",
        "room": "客厅",
        "domain": "voice_assistant",
        "state": "online",
        "attributes": {
            "mode": "stub",
            "role": "voice_entry",
        },
    },
]


def get_mock_devices() -> list[dict[str, Any]]:
    return deepcopy(MOCK_DEVICES)

