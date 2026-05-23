# Architecture

## Session 0

Session 0 is a minimal FastAPI backend. It includes settings, a unified response contract, SQLite schema initialization, mock home device data, a safety path checker, risk classification, an audit event structure, and tests.

## Evolution

Session 1 adds the backend vertical slice and rule-based summaries. Session 2 adds the frontend from the backend schema. Session 3a adds Home Assistant and Xiaomi mapping while keeping mock mode. Session 3b adds external entry and deployment stubs.

## Why Mock Mode First

Mock mode makes the first startup verifiable without touching real devices, real network controls, WeChat data, Xiaoai internals, or company Mac files.

## Host Decisions

The Xiaomi AX1600 and Xiaoai speaker are not deployment hosts. The router should remain a monitored read-only network object by default. The speaker should remain a voice entry/output endpoint without hacking, hooking, flashing, or local database access.

