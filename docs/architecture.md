# Architecture

## Session 0

Session 0 is a minimal FastAPI backend. It includes settings, a unified response contract, SQLite schema initialization, mock home device data, a safety path checker, risk classification, an audit event structure, and tests.

## Session 1

Session 1 adds a backend vertical slice on top of the same mock mode. The API now exposes home status, devices, network status, current environment, command parsing, template reports, confirmation flow, logs, safe settings, timeline, memory event, and lab opportunities.

Commands are parsed with deterministic keyword rules. Reports and summaries are template generated. High-risk actions create confirmation records and remain dry-run after confirmation.

## Evolution

Session 2 adds the frontend from `/openapi.json`. Session 3a adds Home Assistant and Xiaomi mapping while keeping mock mode. Session 3b adds external entry and deployment stubs.

## Why Mock Mode First

Mock mode makes the first startup verifiable without touching real devices, real network controls, WeChat data, Xiaoai internals, or company Mac files.

## Host Decisions

The Xiaomi AX1600 and Xiaoai speaker are not deployment hosts. The router should remain a monitored read-only network object by default. The speaker should remain a voice entry/output endpoint without hacking, hooking, flashing, or local database access.
