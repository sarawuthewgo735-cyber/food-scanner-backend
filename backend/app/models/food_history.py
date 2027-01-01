from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Index, String, Uuid, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class FoodHistory(Base):
    __tablename__ = "food_history"
    __table_args__ = (
        Index("ix_food_history_client_consumed", "client_id", text("consumed_at DESC")),
    )

    history_id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[UUID] = mapped_column(Uuid)
    prediction_id: Mapped[str] = mapped_column(
        ForeignKey("prediction_logs.prediction_id"), unique=True
    )
    food_id: Mapped[int] = mapped_column(ForeignKey("foods.food_id"))
    portion_size: Mapped[str] = mapped_column(String(10))
    multiplier: Mapped[float]
    # snapshot ค่าต้นฉบับ ณ เวลาบันทึก
    serving_size_g: Mapped[float | None]
    calories_kcal: Mapped[float | None]
    protein_g: Mapped[float | None]
    carbohydrates_g: Mapped[float | None]
    fat_g: Mapped[float | None]
    consumed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    food: Mapped["Food"] = relationship(lazy="joined")  # noqa: F821
