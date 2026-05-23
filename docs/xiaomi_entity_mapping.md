# Xiaomi Entity Mapping

## Path

Xiaomi devices should flow through:

```text
Xiaomi device -> Mi Home / Xiaomi Home -> Home Assistant -> Kevin Home AI OS
```

Session 3a does not call Xiaomi private APIs and does not claim a device is definitely Xiaomi unless Home Assistant metadata strongly suggests it.

## Supported Domains

- `sensor`: temperature, humidity, battery, power, energy, air quality
- `binary_sensor`: motion, presence, online/offline
- `switch`: smart switches, plugs, AC companion power state
- `climate`: air conditioner or thermostat entities
- `light`: lights
- `fan`: fans or purifier-like devices
- `media_player`: Xiaoai speaker if exposed by Home Assistant
- `device_tracker`: network or people devices
- `cover`, `lock`, `vacuum`, `remote`: read-only mapped devices

## Room Inference

Room inference uses `friendly_name`, `entity_id`, and metadata:

- `儿童房`, `child`, `kid` -> `儿童房`
- `客厅`, `living` -> `客厅`
- `卧室`, `bedroom` -> `卧室`
- `厨房`, `kitchen` -> `厨房`
- `阳台`, `balcony` -> `阳台`
- otherwise -> `未分配`

## Capability Inference

Capability inference uses domain, `device_class`, unit, state, and attributes:

- `temperature`
- `humidity`
- `battery`
- `power`
- `energy`
- `switch`
- `climate`
- `light`
- `presence`
- `motion`
- `media`
- `router_or_network`
- `air_quality`
- `unknown`

## Source Brand Inference

If the entity metadata contains `xiaomi`, `miio`, `mijia`, `aqara`, `米家`, `小米`, or `lumi`, the mapper sets:

```text
source_brand = xiaomi_or_mijia_possible
```

If the metadata suggests Xiaoai, the mapper sets:

```text
source_brand = inferred_xiaomi_possible
```

These are intentionally cautious labels. They are hints, not proof.

## Current Limits

- No Home Assistant service calls.
- No Xiaomi private token extraction.
- No direct Mi Home API integration.
- No write control.
- Mapping quality depends on entity naming and Home Assistant metadata.

