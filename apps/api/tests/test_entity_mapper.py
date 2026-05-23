from src.entity_mapper import (
    extract_environment_readings,
    map_ha_entities_to_devices,
    map_ha_entity_to_device,
)


SAMPLE_ENTITIES = [
    {
        "entity_id": "sensor.child_room_temperature",
        "state": "26.4",
        "last_changed": "2026-05-23T00:00:00+00:00",
        "attributes": {
            "friendly_name": "儿童房小米温度",
            "device_class": "temperature",
            "unit_of_measurement": "°C",
        },
    },
    {
        "entity_id": "sensor.child_room_humidity",
        "state": "58",
        "last_changed": "2026-05-23T00:00:00+00:00",
        "attributes": {
            "friendly_name": "儿童房湿度",
            "device_class": "humidity",
            "unit_of_measurement": "%",
        },
    },
    {
        "entity_id": "switch.living_room_ac_companion",
        "state": "on",
        "last_changed": "2026-05-23T00:00:00+00:00",
        "attributes": {"friendly_name": "客厅小米空调伴侣"},
    },
    {
        "entity_id": "media_player.xiaoai_speaker",
        "state": "idle",
        "last_changed": "2026-05-23T00:00:00+00:00",
        "attributes": {"friendly_name": "客厅小爱音响"},
    },
    {
        "entity_id": "sun.sun",
        "state": "above_horizon",
        "attributes": {"friendly_name": "Sun"},
    },
    {
        "entity_id": "update.core_update",
        "state": "off",
        "attributes": {"friendly_name": "Update"},
    },
]


def test_entity_mapper_filters_and_maps_home_devices():
    devices = map_ha_entities_to_devices(SAMPLE_ENTITIES)
    ids = {device["id"] for device in devices}

    assert "sun.sun" not in ids
    assert "update.core_update" not in ids
    assert "sensor.child_room_temperature" in ids
    assert "sensor.child_room_humidity" in ids
    assert "switch.living_room_ac_companion" in ids
    assert "media_player.xiaoai_speaker" in ids

    temp = next(device for device in devices if device["id"] == "sensor.child_room_temperature")
    humidity = next(device for device in devices if device["id"] == "sensor.child_room_humidity")
    switch = next(device for device in devices if device["id"] == "switch.living_room_ac_companion")
    speaker = next(device for device in devices if device["id"] == "media_player.xiaoai_speaker")

    assert "temperature" in temp["mapped_capabilities"]
    assert "humidity" in humidity["mapped_capabilities"]
    assert "switch" in switch["mapped_capabilities"]
    assert "media" in speaker["mapped_capabilities"]
    assert temp["room"] == "儿童房"
    assert switch["room"] == "客厅"
    assert speaker["room"] == "客厅"
    assert temp["source"] == "home_assistant"


def test_source_brand_is_inferred_not_forced():
    temp = map_ha_entity_to_device(SAMPLE_ENTITIES[0])
    speaker = map_ha_entity_to_device(SAMPLE_ENTITIES[3])

    assert temp["source_brand"] == "xiaomi_or_mijia_possible"
    assert speaker["source_brand"] == "inferred_xiaomi_possible"


def test_extract_environment_readings_from_mapped_devices():
    devices = map_ha_entities_to_devices(SAMPLE_ENTITIES)
    readings = extract_environment_readings(devices)
    child_room = next(reading for reading in readings if reading["room"] == "儿童房")

    assert child_room["temperature"] == 26.4
    assert child_room["humidity"] == 58
    assert child_room["source_device_id"]

