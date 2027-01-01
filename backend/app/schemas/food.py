from typing import Literal

from pydantic import BaseModel, ConfigDict

PortionSize = Literal["small", "normal", "large"]


class FoodItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    food_id: int
    class_code: str
    food_name_th: str
    food_name_en: str


class FoodList(BaseModel):
    items: list[FoodItem]
    total: int


class NutritionValues(BaseModel):
    calories_kcal: float | None = None
    protein_g: float | None = None
    carbohydrates_g: float | None = None
    fat_g: float | None = None


class FoodDetail(BaseModel):
    food_id: int
    food_name_th: str
    food_name_en: str
    serving_size_g: float | None
    nutrition: NutritionValues
    nutrition_status: Literal["available", "missing"]
    portion_size: PortionSize
    multiplier: float
    adjusted_nutrition: NutritionValues
