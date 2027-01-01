import time
from uuid import uuid4

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import APIError
from app.ml.preprocessing import load_image
from app.models import PredictionLog
from app.repositories import food_repository
from app.schemas.food import FoodItem


def predict(db: Session, classifier, data: bytes) -> dict:
    image = load_image(data)
    if classifier is None:
        raise APIError(503, "MODEL_NOT_READY", "โมเดลยังไม่พร้อมใช้งาน")

    start = time.perf_counter()
    ranked = classifier.predict(image)
    elapsed = round((time.perf_counter() - start) * 1000)

    foods = food_repository.get_many(db, [food_id for food_id, _ in ranked])
    if any(food_id not in foods for food_id, _ in ranked):
        raise APIError(503, "MODEL_NOT_READY", "ข้อมูลอาหารในฐานข้อมูลยังไม่ครบ")
    predictions = [
        {**FoodItem.model_validate(foods[i]).model_dump(), "confidence": round(score, 4)}
        for i, score in ranked
    ]
    threshold = get_settings().low_confidence_threshold
    result = {
        "prediction_id": f"pred_{uuid4().hex}",
        "predictions": predictions,
        # ยังไม่ตั้ง threshold: ให้ผู้ใช้ตรวจสอบผลทุกครั้ง
        "is_low_confidence": threshold is None or ranked[0][1] < threshold,
        "inference_time_ms": elapsed,
    }
    db.add(PredictionLog(**result))
    db.commit()
    return result
