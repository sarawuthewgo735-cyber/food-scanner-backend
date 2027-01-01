from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import APIError
from app.models import FoodHistory
from app.repositories import food_repository, history_repository, prediction_repository
from app.schemas.history import HistoryCreate
from app.services import nutrition_service


def create(db: Session, client_id: UUID, data: HistoryCreate) -> FoodHistory:
    if prediction_repository.get(db, data.prediction_id) is None:
        raise APIError(404, "PREDICTION_NOT_FOUND", "ไม่พบผลการทำนาย")
    food = food_repository.get(db, data.food_id)
    if food is None:
        raise APIError(404, "FOOD_NOT_FOUND", "ไม่พบข้อมูลอาหาร")

    entry = FoodHistory(
        client_id=client_id,
        multiplier=nutrition_service.MULTIPLIERS[data.portion_size],
        serving_size_g=food.nutrition.serving_size_g if food.nutrition else None,
        **nutrition_service.values(food.nutrition),
        **data.model_dump(),
    )
    db.add(entry)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise APIError(409, "DUPLICATE_HISTORY", "ผลการทำนายนี้ถูกบันทึกแล้ว")
    return entry


def list_history(db: Session, client_id: UUID, limit: int, offset: int) -> dict:
    rows, total = history_repository.list_for_client(db, client_id, limit, offset)
    items = []
    for row in rows:
        original = nutrition_service.values(row)
        items.append(
            {
                "history_id": row.history_id,
                "food_id": row.food_id,
                "food_name_th": row.food.food_name_th,
                "portion_size": row.portion_size,
                "multiplier": row.multiplier,
                "nutrition": original,
                "adjusted_nutrition": nutrition_service.scale(original, row.multiplier),
                "nutrition_status": nutrition_service.status(original),
                # SQLite (ใช้ใน test) ไม่เก็บ timezone
                "consumed_at": row.consumed_at
                if row.consumed_at.tzinfo
                else row.consumed_at.astimezone(),
            }
        )
    return {"items": items, "total": total}
