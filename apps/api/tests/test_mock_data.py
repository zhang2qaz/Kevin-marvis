from src.mock_data import get_mock_devices


def test_mock_devices_include_required_home_lab_devices():
    devices = get_mock_devices()
    device_ids = {device["id"] for device in devices}

    assert len(devices) >= 5
    assert "xiaomi_temp_child_room" in device_ids
    assert "router_ax1600" in device_ids
    assert "xiaoai_speaker_living_room" in device_ids

    temp_sensor = next(
        device for device in devices if device["id"] == "xiaomi_temp_child_room"
    )
    assert "temperature" in temp_sensor["attributes"]
    assert "humidity" in temp_sensor["attributes"]

