from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.feedback import FeedbackCreate, FeedbackCreated
from app.services import feedback_service

router = APIRouter(tags=["feedback"])


@router.post("/feedback", response_model=FeedbackCreated, status_code=201)
def create_feedback(data: FeedbackCreate, db: Session = Depends(get_db)):
    return {"feedback_id": feedback_service.create(db, data).feedback_id}
