from datetime import datetime

from sqlalchemy import JSON, DateTime, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class PredictionLog(Base):
    __tablename__ = "prediction_logs"

    prediction_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    predictions: Mapped[list] = mapped_column(JSON().with_variant(JSONB, "postgresql"))
    is_low_confidence: Mapped[bool]
    inference_time_ms: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
