from __future__ import annotations

from typing import Any


ALLOWED_DOMAINS = {
    "sensor",
    "binary_sensor",
    "switch",
    "climate",
    "light",
    "fan",
    "media_player",
    "device_tracker",
    "cover",
    "lock",
    "vacuum",
    "remote",
}

IGNORED_DOMAINS = {
    "sun",
    "weather",
    "update",
    "automation",
    "script",
    "scene",
    "zone",
    "persistent_notification",
}

XIAOMI_HINTS = (
    "xiaomi",
    "miio",
    "mijia",
    "aqara",
    "米家",
    "小米",
    "lumi",
)


def _domain(entity: dict[str, Any]) -> str:
    entity_id = str(entity.get("entity_id", ""))
    if "." not in entity_id:
        return ""
    return entity_id.split(".", 1)[0]


def _attributes(entity: dict[str, Any]) -> dict[str, Any]:
    attributes = entity.get("attributes")
    return attributes if isinstance(attributes, dict) else {}


def _friendly_name(entity: dict[str, Any]) -> str:
    attributes = _attributes(entity)
    return str(attributes.get("friendly_name") or entity.get("entity_id") or "")


def _search_blob(entity: dict[str, Any]) -> str:
    attributes = _attributes(entity)
    return " ".join(
        [
            str(entity.get("entity_id", "")),
            str(attributes.get("friendly_name", "")),
            str(attributes.get("device_class", "")),
            str(attributes.get("unit_of_measurement", "")),
            " ".join(str(value) for value in attributes.values() if isinstance(value, str)),
        ]
    ).lower()


def should_include_entity(entity: dict[str, Any]) -> bool:
    domain = _domain(entity)
    return domain in ALLOWED_DOMAINS and domain not in IGNORED_DOMAINS


def infer_room(entity: dict[str, Any]) -> str:
    blob = _search_blob(entity)
    if any(keyword in blob for keyword in ("儿童房", "child", "kid")):
        return "儿童房"
    if any(keyword in blob for keyword in ("客厅", "living")):
        return "客厅"
    if any(keyword in blob for keyword in ("卧室", "bedroom")):
        return "卧室"
    if any(keyword in blob for keyword in ("厨房", "kitchen")):
        return "厨房"
    if any(keyword in blob for keyword in ("阳台", "balcony")):
        return "阳台"
    return "未分配"


def infer_source_brand(entity: dict[str, Any]) -> str:
    blob = _search_blob(entity)
    if any(hint in blob for hint in XIAOMI_HINTS):
        return "xiaomi_or_mijia_possible"
    if any(hint in blob for hint in ("xiaoai", "小爱")):
        return "inferred_xiaomi_possible"
    return "unknown"


def infer_capabilities(entity: dict[str, Any]) -> list[str]:
    domain = _domain(entity)
    attributes = _attributes(entity)
    blob = _search_blob(entity)
    device_class = str(attributes.get("device_class", "")).lower()
    unit = str(attributes.get("unit_of_measurement", "")).lower()
    capabilities: set[str] = set()

    if "temperature" in {device_class, *attributes.keys()} or "temperature" in blob or "°c" in unit:
        capabilities.add("temperature")
    if "humidity" in {device_class, *attributes.keys()} or "humidity" in blob or unit == "%":
        capabilities.add("humidity")
    if "battery" in {device_class, *attributes.keys()} or "battery" in blob:
        capabilities.add("battery")
    if "power" in {device_class, *attributes.keys()} or "power" in blob or unit in {"w", "kw"}:
        capabilities.add("power")
    if (
        "energy" in {device_class, *attributes.keys()}
        or "energy" in blob
        or unit in {"kwh", "wh"}
    ):
        capabilities.add("energy")
    if domain == "switch":
        capabilities.add("switch")
    if domain == "climate":
        capabilities.add("climate")
        if "current_temperature" in attributes or "temperature" in attributes:
            capabilities.add("temperature")
    if domain == "light":
        capabilities.add("light")
    if domain in {"media_player", "remote"}:
        capabilities.add("media")
    if domain == "device_tracker":
        capabilities.add("presence")
        capabilities.add("router_or_network")
    if device_class in {"motion", "occupancy"} or "motion" in blob:
        capabilities.add("motion")
    if device_class in {"presence"}:
        capabilities.add("presence")
    if device_class in {"aqi", "pm25", "volatile_organic_compounds"} or "air_quality" in blob:
        capabilities.add("air_quality")

    if not capabilities:
        capabilities.add("unknown")

    return sorted(capabilities)


def map_ha_entity_to_device(entity: dict[str, Any]) -> dict[str, Any]:
    domain = _domain(entity)
    attributes = _attributes(entity)
    capabilities = infer_capabilities(entity)
    source_brand = infer_source_brand(entity)
    confidence = 0.45
    if source_brand != "unknown":
        confidence += 0.2
    if "unknown" not in capabilities:
        confidence += 0.2
    if infer_room(entity) != "未分配":
        confidence += 0.1

    return {
        "id": str(entity.get("entity_id", "")),
        "name": _friendly_name(entity),
        "room": infer_room(entity),
        "domain": domain,
        "state": str(entity.get("state", "unknown")),
        "source": "home_assistant",
        "source_brand": source_brand,
        "entity_id": str(entity.get("entity_id", "")),
        "attributes": attributes,
        "last_changed": entity.get("last_changed"),
        "mapped_capabilities": capabilities,
        "mapping_confidence": round(min(confidence, 1.0), 2),
    }


def map_ha_entities_to_devices(entities: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        map_ha_entity_to_device(entity)
        for entity in entities
        if should_include_entity(entity)
    ]


def _number(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def extract_environment_readings(devices: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_room: dict[str, dict[str, Any]] = {}
    for device in devices:
        room = str(device.get("room") or "未分配")
        capabilities = set(device.get("mapped_capabilities") or [])
        state_value = _number(device.get("state"))
        attributes = device.get("attributes") if isinstance(device.get("attributes"), dict) else {}
        reading = by_room.setdefault(
            room,
            {
                "room": room,
                "temperature": None,
                "humidity": None,
                "source_device_id": None,
                "confidence": 0.0,
            },
        )

        if "temperature" in capabilities and reading["temperature"] is None:
            reading["temperature"] = state_value or _number(attributes.get("temperature"))
            reading["source_device_id"] = device.get("id")
            reading["confidence"] = max(float(reading["confidence"]), float(device.get("mapping_confidence") or 0))
        if "humidity" in capabilities and reading["humidity"] is None:
            reading["humidity"] = state_value or _number(attributes.get("humidity"))
            reading["source_device_id"] = reading["source_device_id"] or device.get("id")
            reading["confidence"] = max(float(reading["confidence"]), float(device.get("mapping_confidence") or 0))

    return [
        {
            **reading,
            "temperature": reading["temperature"],
            "humidity": reading["humidity"],
        }
        for reading in by_room.values()
        if reading["temperature"] is not None or reading["humidity"] is not None
    ]

