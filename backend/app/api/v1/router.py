from fastapi import APIRouter

from app.api.v1 import feedback, foods, health, history, predict
from app.schemas.common import ErrorResponse

api_router = APIRouter(prefix="/api/v1", responses={422: {"model": ErrorResponse}})
for module in (predict, foods, history, feedback, health):
    api_router.include_router(module.router)
