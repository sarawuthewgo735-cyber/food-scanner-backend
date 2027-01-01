from typing import Literal

from pydantic import AwareDatetime, BaseModel, Field

from app.schemas.food import NutritionValues, PortionSize


class HistoryCreate(BaseModel):
    prediction_id: str = Field(max_length=40)
    food_id: int = Field(ge=1, le=2_147_483_647)
    portion_size: PortionSize = "normal"
    consumed_at: AwareDatetime


class HistoryCreated(BaseModel):
    history_id: int
    prediction_id: str
    food_id: int
    status: Literal["saved"] = "saved"


class HistoryItem(BaseModel):
    history_id: int
    food_id: int
    food_name_th: str
    portion_size: PortionSize
    multiplier: float
    nutrition: NutritionValues
    adjusted_nutrition: NutritionValues
    nutrition_status: Literal["available", "missing"]
    consumed_at: AwareDatetime


class HistoryList(BaseModel):
    items: list[HistoryItem]
    total: int
