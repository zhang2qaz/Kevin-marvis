# Home Lab Setup

## Current Lab Devices

- Company Mac: first-stage server with strict isolation.
- Windows desktop: future optional worker.
- Xiaomi AX1600: read-only router target.
- Xiaomi gateway or switch hub: future Home Assistant/Xiaomi integration path.
- Xiaoai speaker: future voice input/output endpoint.
- Xiaomi thermometer: future environment sensor.
- Xiaomi AC companion plug: future AC and power state source.

## Session 0 Run

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -e .
python -m uvicorn src.main:app --host 127.0.0.1 --port 8765
```

Health check:

```bash
curl http://127.0.0.1:8765/api/health
```

## Future Home Assistant Integration

Session 3a should add a real Home Assistant adapter only after the Session 1 API and Session 2 frontend are stable. Mock mode must continue to run without a token.

## Future Xiaomi Integration

Xiaomi devices should be mapped through Home Assistant or an explicit supported integration. No speaker hacking, router flashing, or local app database reads are part of the baseline.

## Demo Direction

The showroom demo should start with mock home status, explainable network and environment summaries, clear risk classification, and visible confirmation gates before any real device write is enabled.

