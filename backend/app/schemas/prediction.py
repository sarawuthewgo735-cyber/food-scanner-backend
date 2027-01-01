from pydantic import BaseModel

from app.schemas.food import FoodItem


class Prediction(FoodItem):
    confidence: float


class PredictionResponse(BaseModel):
    prediction_id: str
    predictions: list[Prediction]
    is_low_confidence: bool
    inference_time_ms: int
