from fastapi import APIRouter, Request

from app.core.database import check_database
from app.core.errors import APIError
from app.schemas.common import ErrorResponse, HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse, responses={503: {"model": ErrorResponse}})
def health(request: Request):
    database = "connected" if check_database() else "disconnected"
    # Phase 7 จะกำหนด app.state.model เมื่อโหลดโมเดลสำเร็จ
    model = "loaded" if getattr(request.app.state, "model", None) is not None else "not_loaded"
    details = {"database": database, "model": model}

    if database != "connected":
        raise APIError(503, "DATABASE_UNAVAILABLE", "ฐานข้อมูลไม่พร้อมใช้งาน", details)
    if model != "loaded":
        raise APIError(503, "MODEL_NOT_READY", "โมเดลยังไม่พร้อมใช้งาน", details)
    return HealthResponse(status="ok", **details)
