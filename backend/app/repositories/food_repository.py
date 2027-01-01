from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import Food


def get(db: Session, food_id: int) -> Food | None:
    return db.get(Food, food_id)


def get_many(db: Session, food_ids: list[int]) -> dict[int, Food]:
    rows = db.scalars(select(Food).where(Food.food_id.in_(food_ids)))
    return {food.food_id: food for food in rows}


def search(db: Session, keyword: str | None) -> list[Food]:
    query = select(Food).order_by(Food.food_id)
    if keyword:
        columns = (Food.class_code, Food.food_name_th, Food.food_name_en)
        query = query.where(or_(*(c.icontains(keyword, autoescape=True) for c in columns)))
    return list(db.scalars(query))
