from fastapi import APIRouter, Depends, File, Request, UploadFile
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.errors import APIError
from app.schemas.prediction import PredictionResponse
from app.services import prediction_service

router = APIRouter(tags=["prediction"])


@router.post("/predict", response_model=PredictionResponse)
def predict(request: Request, image: UploadFile = File(), db: Session = Depends(get_db)):
    limit = get_settings().max_upload_mb * 1024 * 1024
    data = image.file.read(limit + 1)
    if len(data) > limit:
        raise APIError(413, "FILE_TOO_LARGE", "ไฟล์มีขนาดใหญ่เกินกำหนด")
    return prediction_service.predict(db, getattr(request.app.state, "model", None), data)
