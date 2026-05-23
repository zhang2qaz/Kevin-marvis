from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import init_db
from .schemas import ApiResponse, success_response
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

