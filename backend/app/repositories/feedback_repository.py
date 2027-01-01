from sqlalchemy.orm import Session

from app.models import Feedback


def add(db: Session, feedback: Feedback) -> Feedback:
    db.add(feedback)
    db.commit()
    return feedback
