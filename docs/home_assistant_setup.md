# Home Assistant Setup

## Goal

Session 3a connects Kevin Home AI OS to Home Assistant in read-only mode. It reads state from `/api/` and `/api/states`, maps entities into Home AI OS devices, and falls back to mock mode when Home Assistant is disabled or unavailable.

## Enable Home Assistant

Run Home Assistant on the home network and confirm the web UI is reachable, usually at:

```text
http://<HA_IP>:8123
```

## Create a Long-Lived Access Token

In Home Assistant, open the user profile page and create a Long-Lived Access Token. Treat it like a password.

Do not paste the token into README, docs, issues, commits, or logs.

## Configure Local Environment

Create a local `.env` file:

```bash
cd /Users/kevinzhang/Kevin-marvis
cp .env.example .env
```

Set:

```bash
HOME_ASSISTANT_MOCK=false
HOME_ASSISTANT_URL=http://<HA_IP>:8123
HOME_ASSISTANT_TOKEN=<your_long_lived_access_token>
```

## Verify REST State Access

Start the backend:

```bash
cd apps/api
source .venv/bin/activate
python -m uvicorn src.main:app --host 127.0.0.1 --port 8765
```

Check:

```bash
curl http://127.0.0.1:8765/api/home-assistant/status
curl http://127.0.0.1:8765/api/home-assistant/entities
curl http://127.0.0.1:8765/api/home-assistant/mapped-devices
```

## Xiaomi Home / Xiaomi Miio

Xiaomi devices should enter Kevin Home AI OS through Home Assistant integrations such as Xiaomi Home, Xiaomi Miio, Aqara, or related integrations exposed in the Home Assistant UI.

Do not retrieve private Xiaomi tokens, call private Mi Home APIs, or bypass Xiaomi/Home Assistant security. Configure Xiaomi devices in Mi Home first, then expose them as Home Assistant entities.

## Find Entity IDs

Use Home Assistant Developer Tools or this backend endpoint:

```bash
curl http://127.0.0.1:8765/api/home-assistant/entities
```

Look for entity IDs such as:

- `sensor.child_room_temperature`
- `sensor.child_room_humidity`
- `switch.living_room_ac_companion`
- `media_player.xiaoai_speaker`

## Safety

- Session 3a only performs GET requests.
- No Home Assistant service calls are implemented.
- No router, switch, climate, or device write action is executed.
- Token values are never returned in API responses.
- If a token leaks, revoke it in Home Assistant and create a new one.

