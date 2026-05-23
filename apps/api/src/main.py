from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session

from .command_parser import ParsedCommand, parse_command
from .confirmation import confirm_code, create_confirmation
from .database import get_session, init_db
from .home_status import (
    build_home_summary_text,
    get_environment_current,
    get_home_status,
    get_network_devices,
    get_network_status,
)
from .logs import list_command_logs
from .mock_data import get_mock_devices
from .models import CommandLog, HomeEvent
from .report_generator import generate_report, list_reports
from .safety import RiskLevel
from .schemas import (
    ApiResponse,
    CommandRequest,
    ConfirmRequest,
    MemoryEventRequest,
    ReportGenerateRequest,
    error_response,
    success_response,
)
from .settings import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Kevin Home AI OS API",
    version=get_settings().app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=ApiResponse)
def health_check() -> ApiResponse:
    settings = get_settings()
    mode = "mock" if settings.home_assistant_mock else "real_configured"
    return success_response(
        {
            "app_name": settings.app_name,
            "version": settings.app_version,
            "status": "healthy",
            "mode": mode,
        }
    )


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _record_command_log(
    session: Session,
    request: CommandRequest,
    parsed: ParsedCommand,
    status: str,
    result_summary: str,
) -> CommandLog:
    log = CommandLog(
        source=request.source,
        user_id=request.user_id,
        command_text=request.command,
        parsed_intent=parsed.intent,
        risk_level=parsed.risk_level.value,
        status=status,
        result_summary=result_summary,
    )
    session.add(log)
    session.commit()
    session.refresh(log)
    return log


def _unknown_command_text() -> str:
    return (
        "暂时没有识别这条命令。当前可用命令包括：家里现在怎么样、"
        "今天家里有什么异常、AX1600 状态怎么样、孩子房间温度怎么样、"
        "生成一份家庭日报、重启路由器。"
    )


def _handle_read_or_low_risk_command(parsed: ParsedCommand) -> dict[str, object]:
    status = get_home_status()
    environment = get_environment_current()
    network = get_network_status()
    room = environment["rooms"][0]

    response_map = {
        "home_status": build_home_summary_text(),
        "home_anomalies": "当前未发现需要立即处理的家庭异常，建议继续观察儿童房夜间温度变化。",
        "network_report": (
            f"最近一周网络摘要使用 mock 数据：{network['router_name']} 在线，"
            f"DNS 状态 {network['dns_status']}，未发现陌生设备。"
        ),
        "network_devices": "当前 mock 在线设备包括 AX1600、公司 Mac、小爱音响和客厅空调伴侣。",
        "unknown_devices": "当前 unknown_device_count 为 0，未发现陌生设备接入。",
        "router_status": (
            f"{network['router_name']} 当前在线，网关 {network['gateway_ip']}，"
            "本轮仅只读监控，不执行控制动作。"
        ),
        "child_room_temperature": (
            f"{room['room']} 当前温度 {room['temperature']} 度，湿度 "
            f"{room['humidity']}%，舒适度 {room['comfort_score']}。"
        ),
        "environment_history": "最近 24 小时温度变化尚未接入真实历史数据，本轮使用当前 mock 状态作为基线。",
        "ac_status": "客厅空调伴侣当前为 on，mock 功率 820W，今日用电 3.2kWh。",
        "energy_anomaly": "当前未发现空调异常耗电；后续接入历史功耗后可做趋势判断。",
        "generate_daily_report": generate_report("daily")["content"],
        "generate_weekly_report": "家庭周报将在后续基于历史事件生成；当前 Session 1 已具备日报模板。",
        "generate_network_report": generate_report("network")["content"],
        "generate_showroom_script": "展厅讲解稿：Kevin Home AI OS 展示家庭长期上下文、安全边界和主动运维能力。",
        "product_opportunities": "产品化机会包括家庭 AI 运维、长期上下文、儿童房环境观察、网络异常检测和 AI 原生中控。",
        "record_product_hypothesis": "已识别为产品假设记录命令；请使用 /api/memory/event 写入结构化事件。",
        "unknown": _unknown_command_text(),
    }

    return {
        "intent": parsed.intent,
        "risk_level": parsed.risk_level.value,
        "confirmation_required": False,
        "status": status["household_summary"]["status"],
        "response_text": response_map.get(parsed.intent, _unknown_command_text()),
    }


@app.post("/api/command", response_model=ApiResponse)
def run_command(
    request: CommandRequest,
    session: Session = Depends(get_session),
) -> ApiResponse:
    parsed = parse_command(request.command)

    if parsed.risk_level == RiskLevel.LEVEL_3_HIGH_RISK:
        log = _record_command_log(
            session,
            request,
            parsed,
            "confirmation_required",
            "高风险动作已进入确认流程；MVP dry-run，不执行真实动作。",
        )
        confirmation, code = create_confirmation(session, log.id or 0)
        return success_response(
            {
                "intent": parsed.intent,
                "risk_level": parsed.risk_level.value,
                "confirmation_required": True,
                "confirmation_id": str(confirmation.id),
                "confirmation_code_for_dev_only": code,
                "message": "这是高风险动作。MVP 已生成确认码，但不会真实执行路由器重启。",
            }
        )

    if parsed.risk_level == RiskLevel.LEVEL_2_MEDIUM_RISK:
        response = {
            "intent": parsed.intent,
            "risk_level": parsed.risk_level.value,
            "confirmation_required": False,
            "executed": False,
            "status": "disabled_dry_run",
            "response_text": "本轮不执行真实设备控制，只返回 disabled/dry-run 结果。",
        }
        _record_command_log(
            session,
            request,
            parsed,
            "disabled_dry_run",
            response["response_text"],
        )
        return success_response(response)

    response = _handle_read_or_low_risk_command(parsed)
    _record_command_log(
        session,
        request,
        parsed,
        "completed",
        str(response["response_text"])[:500],
    )
    return success_response(response)


@app.get("/api/home/status", response_model=ApiResponse)
def home_status() -> ApiResponse:
    return success_response(get_home_status())


@app.get("/api/devices", response_model=ApiResponse)
def devices() -> ApiResponse:
    return success_response({"items": get_mock_devices(), "total": len(get_mock_devices())})


@app.get("/api/network/status", response_model=ApiResponse)
def network_status() -> ApiResponse:
    return success_response(get_network_status())


@app.get("/api/network/devices", response_model=ApiResponse)
def network_devices() -> ApiResponse:
    items = get_network_devices()
    return success_response({"items": items, "total": len(items)})


@app.get("/api/environment/current", response_model=ApiResponse)
def environment_current() -> ApiResponse:
    return success_response(get_environment_current())


@app.post("/api/reports/generate", response_model=ApiResponse)
def reports_generate(request: ReportGenerateRequest) -> ApiResponse:
    return success_response(generate_report(request.type))


@app.get("/api/reports", response_model=ApiResponse)
def reports() -> ApiResponse:
    return success_response({"items": list_reports(), "total": len(list_reports())})


@app.post("/api/confirm", response_model=ApiResponse)
def confirm(
    request: ConfirmRequest,
    session: Session = Depends(get_session),
) -> ApiResponse:
    confirmed, confirmation, message = confirm_code(
        session,
        request.confirmation_id,
        request.code,
    )
    if not confirmed:
        return error_response(
            "confirmation_failed",
            message,
            {"confirmation_id": request.confirmation_id},
        )

    return success_response(
        {
            "confirmation_id": str(confirmation.id) if confirmation else request.confirmation_id,
            "confirmed": True,
            "status": "confirmed",
            "message": message,
        }
    )


@app.get("/api/logs", response_model=ApiResponse)
def logs(session: Session = Depends(get_session)) -> ApiResponse:
    items = list_command_logs(session)
    return success_response({"command_logs": items, "audit_logs": [], "total": len(items)})


@app.get("/api/settings", response_model=ApiResponse)
def settings_summary() -> ApiResponse:
    settings = get_settings()
    return success_response(
        {
            "app_name": settings.app_name,
            "app_env": settings.app_env,
            "app_version": settings.app_version,
            "home_assistant_mock": settings.home_assistant_mock,
            "router_type": settings.router_type,
            "router_readonly": settings.router_readonly,
            "lan_cidr": settings.lan_cidr,
            "llm_provider": settings.llm_provider,
            "llm_summary_enabled": settings.llm_summary_enabled,
            "high_risk_actions_enabled": settings.enable_high_risk_actions,
            "confirmation_required": settings.confirmation_required,
        }
    )


@app.get("/api/home/timeline", response_model=ApiResponse)
def home_timeline() -> ApiResponse:
    return success_response(
        {
            "items": [
                {
                    "event_type": "system_started",
                    "title": "Session 1 backend vertical slice is running",
                    "timestamp": _now_iso(),
                },
                {
                    "event_type": "mock_devices_loaded",
                    "title": "Mock home devices loaded",
                    "timestamp": _now_iso(),
                },
                {
                    "event_type": "safety_policy_enabled",
                    "title": "Safety policy baseline enabled",
                    "timestamp": _now_iso(),
                },
            ]
        }
    )


@app.post("/api/memory/event", response_model=ApiResponse)
def memory_event(
    request: MemoryEventRequest,
    session: Session = Depends(get_session),
) -> ApiResponse:
    event = HomeEvent(
        event_type=request.event_type,
        source="api",
        severity="info",
        title=request.title,
        description=request.description,
    )
    session.add(event)
    session.commit()
    session.refresh(event)
    return success_response(
        {
            "id": event.id,
            "timestamp": event.timestamp.isoformat(),
            "event_type": event.event_type,
            "source": event.source,
            "title": event.title,
            "description": event.description,
        }
    )


@app.get("/api/lab/product-opportunities", response_model=ApiResponse)
def product_opportunities() -> ApiResponse:
    return success_response(
        {
            "items": [
                {"title": "家庭 AI 运维", "summary": "把网络、设备、环境状态转化为可行动建议。"},
                {"title": "家庭长期上下文", "summary": "沉淀家庭事件、偏好、异常和决策记录。"},
                {"title": "儿童房环境与作息观察", "summary": "围绕温湿度、舒适度和作息做长期分析。"},
                {"title": "网络异常检测", "summary": "识别陌生设备、DNS 异常和连接质量波动。"},
                {"title": "AI 原生智能家装中控", "summary": "把 AI OS 作为未来智能家装产品的中控层。"},
            ]
        }
    )
