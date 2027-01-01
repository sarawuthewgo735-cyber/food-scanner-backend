from sqlalchemy import CheckConstraint, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base

FIELDS = ("calories_kcal", "protein_g", "carbohydrates_g", "fat_g")


class Nutrition(Base):
    __tablename__ = "nutrition"
    __table_args__ = tuple(
        CheckConstraint(f"{name} >= 0", name=name) for name in ("serving_size_g", *FIELDS)
    )

    food_id: Mapped[int] = mapped_column(ForeignKey("foods.food_id"), primary_key=True)
    serving_size_g: Mapped[float | None]
    calories_kcal: Mapped[float | None]
    protein_g: Mapped[float | None]
    carbohydrates_g: Mapped[float | None]
    fat_g: Mapped[float | None]
    source: Mapped[str | None] = mapped_column(Text)
