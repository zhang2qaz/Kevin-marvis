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

## 当前没有实现

- command API
- home status
- frontend
- real Home Assistant
- Xiaomi real integration
- WeChat
- Xiaoai
- router control
- LLM summary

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

## 下一轮 Session 1

Session 1 做后端 vertical slice：`/api/command`、`/api/home/status`、`/api/devices`、`/api/network/status`、`/api/environment/current`、`/api/reports/generate`、`/api/confirm`、`/api/logs`。先用 rule-based/template summary 跑通，不依赖 LLM。

