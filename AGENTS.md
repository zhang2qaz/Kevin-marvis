# Kevin Home AI OS Agent Contract

## Fixed Engineering Contract

1. Kevin Home AI OS is a home long-memory AI operating system lab prototype, not a generic smart home dashboard.
2. All APIs must use the unified response format:
   `{"ok": true, "data": {}, "error": null, "meta": {"request_id": "...", "timestamp": "..."}}`.
3. All API errors must use:
   `{"code": "...", "message": "...", "details": {}}`.
4. Risk levels are fixed as `LEVEL_0_READ_ONLY`, `LEVEL_1_LOW_RISK`, `LEVEL_2_MEDIUM_RISK`, `LEVEL_3_HIGH_RISK`, and `LEVEL_4_FORBIDDEN`.
5. The baseline safety policy is allowlist-first file access, forbidden path denial, company-sensitive path denial, and no implicit scanning of the company Mac.
6. Mock and real adapters must be explicit. Mock data must never pretend to be a real device integration.
7. Empty shells that pretend to be product functionality are not allowed.
8. `NotImplementedError` is not allowed as MVP user-facing functionality.
9. Do not create large empty directory trees ahead of the session that needs them.
10. Every real device integration must keep a mock fallback.
11. All external write operations are disabled by default.
12. All high-risk actions require a second confirmation.
13. Frontend and backend fields must follow the OpenAPI schema.
14. Session 1 must export or document `/openapi.json`.
15. Every session must include an acceptance script or clear acceptance commands.
16. Every session must pass `pytest` before commit.
17. Session 1 command parsing is rule-based; LLM remains an optional enhancement only.
18. Session 1 high-risk execution remains dry-run even after confirmation.
19. Session 2 frontend must use `/openapi.json` as the field contract and must not guess response fields.
20. Session 2 frontend is limited to Command Center, Home Status, and Network Ops.
21. Frontend pages must render defensively when backend fields are missing.
22. New frontend pages require a stable backend API schema first.
23. Command Center high-risk confirmation remains dry-run and must not execute real device control.
24. Session 3a Home Assistant integration is read-only: GET `/api/` and `/api/states` only.
25. Home Assistant service calls and all real device write actions remain forbidden.
26. Real device integrations must preserve mock fallback and must not break frontend MVP pages.
27. Session 3b is the earliest session for external entry stubs such as WeCom/webhook and voice.

## Session 1 Implemented API

- `GET /api/health`
- `GET /api/home/status`
- `GET /api/devices`
- `GET /api/network/status`
- `GET /api/network/devices`
- `GET /api/environment/current`
- `POST /api/command`
- `POST /api/reports/generate`
- `GET /api/reports`
- `POST /api/confirm`
- `GET /api/logs`
- `GET /api/settings`
- `GET /api/home/timeline`
- `POST /api/memory/event`
- `GET /api/lab/product-opportunities`

## Session 2 Implemented Frontend

- `apps/web` is a Vite React TypeScript app.
- Pages are limited to Command Center, Home Status, and Network Ops.
- The API client supports the Session 1 unified response contract and displays API errors with code, message, and request id when present.
- The frontend is aligned to `/openapi.json`, Session 1 actual responses, and backend schemas.
- High-risk confirmation displays `confirmation_code_for_dev_only` only for local MVP validation; production must not expose confirmation codes in plaintext.

## Session 3a Implemented Integration

- `apps/api/src/home_assistant.py` provides a read-only Home Assistant client.
- `apps/api/src/entity_mapper.py` maps Home Assistant entities into Kevin Home AI OS devices.
- Home Assistant tokens are loaded only from local environment and are never returned by API responses.
- `/api/devices`, `/api/home/status`, and `/api/environment/current` prefer Home Assistant mapped devices when reachable and fall back to mock data otherwise.
- Frontend Home Status shows Home Assistant mode, reachability, entity count, and mapping metadata without adding new pages.

## Session Plan

| Session | Input | Output | Acceptance |
| --- | --- | --- | --- |
| Session 0 | Empty or existing repository | Runnable backend foundation with health, settings, database schema, mock data, safety checks, docs, and tests | `pytest` passes and `/api/health` returns healthy mock status |
| Session 1 | Session 0 artifact | Backend vertical slice with command, home status, devices, network, environment, reports, confirmation, logs, settings, timeline, memory event, and lab opportunities APIs; summaries are rule-based templates, not LLM-dependent | Acceptance script covers `GET /api/health`, `GET /api/home/status`, `POST /api/command {"command":"家里现在怎么样"}`, `POST /api/command {"command":"重启路由器"}`, `POST /api/reports/generate {"type":"daily"}`, `POST /api/confirm`, and `GET /api/logs` |
| Session 2 | Session 1 artifact plus FastAPI `/openapi.json` | Frontend MVP with Command Center, Home Status, and Network Ops pages | Frontend displays mock home status, sends commands, shows dry-run confirmation codes, and displays network ops data using schema-derived fields |
| Session 3a | Session 2 artifact | Home Assistant read-only adapter and Xiaomi/Mi Home entity mapping | Mock mode remains available; without Home Assistant the app still runs, and with a token it can read and map entities |
| Session 3b | Session 3a artifact | External entry and deployment stubs: WeCom/webhook stub, voice stub, launchd, Tailscale/Cloudflare docs | WeChat and voice paths are disabled when unconfigured and never pretend to be available |
