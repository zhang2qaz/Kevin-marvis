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

## Session Plan

| Session | Input | Output | Acceptance |
| --- | --- | --- | --- |
| Session 0 | Empty or existing repository | Runnable backend foundation with health, settings, database schema, mock data, safety checks, docs, and tests | `pytest` passes and `/api/health` returns healthy mock status |
| Session 1 | Session 0 artifact | Backend vertical slice with `/api/command`, `/api/home/status`, `/api/devices`, `/api/network/status`, `/api/environment/current`, `/api/reports/generate`, `/api/confirm`, and `/api/logs`; summaries are rule-based templates, not LLM-dependent | Acceptance script covers `GET /api/health`, `GET /api/home/status`, `POST /api/command {"command":"家里现在怎么样"}`, `POST /api/command {"command":"重启路由器"}`, and `POST /api/reports/generate {"type":"daily"}` |
| Session 2 | Session 1 artifact plus FastAPI `/openapi.json` | Frontend MVP with Command Center, Home Status, and Network Ops pages | Frontend displays mock home status, sends commands, and shows confirmation codes using schema-derived fields |
| Session 3a | Session 2 artifact | Home Assistant real adapter and Xiaomi entity mapping | Mock mode remains available; without Home Assistant the app still runs, and with a token it can read entities |
| Session 3b | Session 3a artifact | External entry and deployment stubs: WeCom/webhook stub, voice stub, launchd, Tailscale/Cloudflare docs | WeChat and voice paths are disabled when unconfigured and never pretend to be available |

