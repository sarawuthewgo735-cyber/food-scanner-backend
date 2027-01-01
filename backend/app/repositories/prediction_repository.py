from sqlalchemy.orm import Session

from app.models import PredictionLog


def get(db: Session, prediction_id: str) -> PredictionLog | None:
    return db.get(PredictionLog, prediction_id)
