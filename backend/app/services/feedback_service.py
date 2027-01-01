from sqlalchemy.orm import Session

from app.core.errors import APIError
from app.models import Feedback
from app.repositories import feedback_repository, food_repository, prediction_repository
from app.schemas.feedback import FeedbackCreate


def create(db: Session, data: FeedbackCreate) -> Feedback:
    if prediction_repository.get(db, data.prediction_id) is None:
        raise APIError(404, "PREDICTION_NOT_FOUND", "ไม่พบผลการทำนาย")
    if data.corrected_food_id and food_repository.get(db, data.corrected_food_id) is None:
        raise APIError(404, "FOOD_NOT_FOUND", "ไม่พบข้อมูลอาหาร")
    return feedback_repository.add(db, Feedback(**data.model_dump()))
