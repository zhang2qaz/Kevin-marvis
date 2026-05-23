# Kevin Home AI OS

Kevin Home AI OS 是一个家庭长期 AI 操作系统实验室原型，不是普通智能家居控制面板。

## Session 0 已实现

- FastAPI health check
- Settings 加载
- SQLite schema 初始化
- Mock devices
- Safety path checker
- AGENTS.md 工程契约
- pytest 基础测试

## Session 1 已实现

- Backend vertical slice API
- Rule-based command parser
- Rule-based/template 家庭状态摘要
- Template reports
- High-risk confirmation dry-run flow
- Command logs
- Safe settings summary
- Mock timeline, memory event, and product opportunities API

## 当前没有实现

- frontend
- real Home Assistant
- Xiaomi real integration
- WeChat
- Xiaoai
- router control
- LLM summary

Session 1 仍不接真实设备、不调用 LLM、不执行真实路由器控制。高风险动作只生成确认码并保持 dry-run。

## Session 1 API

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

## 安装与启动

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -e .
python -m uvicorn src.main:app --host 127.0.0.1 --port 8765
```

也可以从仓库根目录运行：

```bash
./scripts/start_api.sh
```

## 测试

```bash
cd apps/api
pytest
```

## 第一次启动验收

访问：

```bash
curl http://127.0.0.1:8765/api/health
```

应该看到统一 response contract，`ok` 为 `true`，`data.app_name` 为 `KevinHomeAIOS`，`data.version` 为 `0.1.0`，`data.status` 为 `healthy`，`data.mode` 为 `mock`。

## Session 1 验收脚本

```bash
curl http://127.0.0.1:8765/api/health
curl http://127.0.0.1:8765/api/home/status

curl -X POST http://127.0.0.1:8765/api/command \
  -H "Content-Type: application/json" \
  -d '{"command":"家里现在怎么样","source":"test","user_id":"kevin"}'

curl -X POST http://127.0.0.1:8765/api/command \
  -H "Content-Type: application/json" \
  -d '{"command":"重启路由器","source":"test","user_id":"kevin"}'

curl -X POST http://127.0.0.1:8765/api/reports/generate \
  -H "Content-Type: application/json" \
  -d '{"type":"daily"}'

curl -X POST http://127.0.0.1:8765/api/confirm \
  -H "Content-Type: application/json" \
  -d '{"confirmation_id":"<ID>","code":"<CODE>"}'

curl http://127.0.0.1:8765/api/logs
```

`confirmation_code_for_dev_only` 只为本地 MVP 验收返回。生产环境不得明文返回确认码，只能通过受控确认通道交付。

## OpenAPI

FastAPI 自动提供 `http://127.0.0.1:8765/openapi.json`。Session 2 前端开发必须以 `/openapi.json` 为字段来源，不得自己猜 response 字段。

## 下一轮 Session 2

Session 2 做前端 MVP：Command Center、Home Status、Network Ops。字段必须来自 `/openapi.json` 或后端 schema。
