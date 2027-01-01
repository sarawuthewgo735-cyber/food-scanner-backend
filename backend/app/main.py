from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.errors import register_error_handlers
from app.ml.classifier import load_classifier

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = load_classifier(get_settings())  # โหลดครั้งเดียว
    yield


app = FastAPI(title="AI Food Scanner API", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origin_list,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
register_error_handlers(app)
app.include_router(api_router)
