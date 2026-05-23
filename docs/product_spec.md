# Product Spec

## Positioning

Kevin Home AI OS is a long-memory home AI operating system lab prototype. It is intended to understand home context, support operations, and assist decisions over time.

## Current Home Devices

- Company Mac as the first-stage Home AI OS server, with strict directory isolation.
- Windows desktop as an optional future high-performance worker.
- Xiaomi AX1600 router as a read-only monitored network object.
- Xiaomi switch hub or gateway devices for future Home Assistant or Xiaomi Home integration.
- Xiaoai speaker as future voice input/output only.
- Xiaomi thermometer for future comfort and child-room environment analysis.
- Xiaomi AC companion plug for future air-conditioner control, power data, and state analysis.
- WeChat or WeCom as future remote entry, without local database reading or automatic personal WeChat sending.

## MVP Vertical Slice

The first product slice should answer basic home status questions, show mock device and environment state, classify risky commands, and require confirmation for high-risk operations.

Session 1 implements that slice with mock-only data, rule-based command parsing, template reports, command logs, and dry-run confirmation for high-risk operations.

## Future Product Direction

The home lab should become a demo-ready reference for intelligent home renovation products, combining memory, operations, safety, device context, and explainable household reports.
