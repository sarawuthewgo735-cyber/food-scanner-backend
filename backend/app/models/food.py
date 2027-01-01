from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Food(Base):
    __tablename__ = "foods"

    food_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    class_code: Mapped[str] = mapped_column(String(100), unique=True)
    food_name_th: Mapped[str] = mapped_column(String(200))
    food_name_en: Mapped[str] = mapped_column(String(200))

    nutrition: Mapped["Nutrition | None"] = relationship(lazy="joined")  # noqa: F821
