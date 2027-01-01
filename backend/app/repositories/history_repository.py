from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import FoodHistory


def list_for_client(db: Session, client_id: UUID, limit: int, offset: int):
    condition = FoodHistory.client_id == client_id
    total = db.scalar(select(func.count()).select_from(FoodHistory).where(condition))
    query = (
        select(FoodHistory)
        .where(condition)
        .order_by(FoodHistory.consumed_at.desc(), FoodHistory.history_id.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(db.scalars(query)), total
