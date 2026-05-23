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

## Session 2 已实现

- Vite React TypeScript frontend MVP
- Command Center
- Home Status
- Network Ops
- Local-only CORS for `http://127.0.0.1:5173` and `http://localhost:5173`
- API client for the Session 1 unified response contract
- High-risk confirmation card with dry-run confirmation flow

## Session 3a 已实现

- Home Assistant real read-only adapter
- `GET /api/` and `GET /api/states` read-only access through Home Assistant REST API
- Xiaomi / Mi Home / Aqara possible entity mapping
- Mock fallback when Home Assistant is disabled, unconfigured, or unreachable
- Home Status frontend card for Home Assistant mode/reachability/entity count
- Device cards can display `source`, `entity_id`, `mapped_capabilities`, `source_brand`, and `mapping_confidence`

## 当前没有实现

- WeChat
- Xiaoai
- Home Assistant write/service calls
- Xiaomi private API integration
- router control
- LLM summary
- login / permissions system
- production deployment

Session 3a 只读取 Home Assistant state，不调用 service，不执行任何真实设备写操作。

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

后端：

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -e .
python -m uvicorn src.main:app --host 127.0.0.1 --port 8765
```

前端：

```bash
cd apps/web
npm install
npm run dev
```

前端访问地址：`http://127.0.0.1:5173`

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

## Session 2 页面

- Command Center：发送命令、生成家庭日报、显示高风险确认卡片、查看最近日志。
- Home Status：展示家庭摘要、儿童房温湿度、舒适度、设备列表、建议和异常。
- Network Ops：展示 AX1600 router stub、网关、只读状态、延迟、DNS、未知设备和 LAN mock devices。

`confirmation_code_for_dev_only` 只用于本地开发验收。生产环境不能明文返回确认码。

## 下一轮 Session 3b

Session 3b 做外部入口与部署 stub：WeCom/webhook stub、voice stub、launchd、Tailscale/Cloudflare 文档。微信和语音未配置时必须 disabled，不得假装可用。

## Home Assistant Read-only Mode

创建本地 `.env`，不要提交：

```bash
cd /Users/kevinzhang/Kevin-marvis
cp .env.example .env
```

修改本地 `.env`：

```bash
HOME_ASSISTANT_MOCK=false
HOME_ASSISTANT_URL=http://<HA_IP>:8123
HOME_ASSISTANT_TOKEN=<your_long_lived_access_token>
```

启动后端：

```bash
cd apps/api
source .venv/bin/activate
python -m uvicorn src.main:app --host 127.0.0.1 --port 8765
```

验证：

```bash
curl http://127.0.0.1:8765/api/home-assistant/status
curl http://127.0.0.1:8765/api/home-assistant/entities
curl http://127.0.0.1:8765/api/home-assistant/mapped-devices
```

安全说明：token 只放本地 `.env`，不写入 git，不发给外部服务，不打印到日志。如果 token 泄漏，立刻在 Home Assistant 中撤销并重建。

Session 3a 新增 API：

- `GET /api/home-assistant/status`
- `GET /api/home-assistant/entities`
- `GET /api/home-assistant/mapped-devices`
