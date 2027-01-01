import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from starlette.exceptions import HTTPException

logger = logging.getLogger(__name__)


class APIError(Exception):
    def __init__(self, status_code: int, code: str, message: str, details: Any = None):
        self.status_code = status_code
        self.code = code
        self.message = message
        self.details = details


def error_response(status_code: int, code: str, message: str, details: Any = None) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message, "details": details}},
    )


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(APIError)
    async def handle_api_error(request: Request, exc: APIError):
        return error_response(exc.status_code, exc.code, exc.message, exc.details)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError):
        details = [
            {"field": ".".join(str(p) for p in e["loc"]), "message": e["msg"]}
            for e in exc.errors()
        ]
        return error_response(422, "VALIDATION_ERROR", "ข้อมูลไม่ผ่านการตรวจสอบ", details)

    @app.exception_handler(HTTPException)
    async def handle_http_error(request: Request, exc: HTTPException):
        return error_response(exc.status_code, "INVALID_REQUEST", "คำขอไม่ถูกต้อง")

    @app.exception_handler(OperationalError)
    async def handle_database_error(request: Request, exc: OperationalError):
        logger.error("Database unavailable: %s", type(exc).__name__)
        return error_response(503, "DATABASE_UNAVAILABLE", "ฐานข้อมูลไม่พร้อมใช้งาน")

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception):
        logger.error("Unhandled error", exc_info=exc)
        return error_response(500, "INTERNAL_SERVER_ERROR", "เกิดข้อผิดพลาดภายในระบบ")
