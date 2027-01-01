from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.errors import APIError
from app.repositories import food_repository
from app.schemas.food import FoodDetail, FoodList, PortionSize
from app.services import nutrition_service

router = APIRouter(tags=["foods"])


@router.get("/foods", response_model=FoodList)
def list_foods(search: str | None = Query(None, max_length=100), db: Session = Depends(get_db)):
    items = food_repository.search(db, search)
    return {"items": items, "total": len(items)}


@router.get("/foods/{food_id}", response_model=FoodDetail)
def get_food(
    food_id: int = Path(ge=1, le=2_147_483_647),
    portion_size: PortionSize = "normal",
    db: Session = Depends(get_db),
):
    food = food_repository.get(db, food_id)
    if food is None:
        raise APIError(404, "FOOD_NOT_FOUND", "ไม่พบข้อมูลอาหาร")
    original = nutrition_service.values(food.nutrition)
    multiplier = nutrition_service.MULTIPLIERS[portion_size]
    return {
        "food_id": food.food_id,
        "food_name_th": food.food_name_th,
        "food_name_en": food.food_name_en,
        "serving_size_g": food.nutrition.serving_size_g if food.nutrition else None,
        "nutrition": original,
        "nutrition_status": nutrition_service.status(original),
        "portion_size": portion_size,
        "multiplier": multiplier,
        "adjusted_nutrition": nutrition_service.scale(original, multiplier),
    }
