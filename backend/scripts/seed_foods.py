"""นำเข้า data/food_classes.json และ data/nutrition.csv (ถ้ามี) รันซ้ำได้"""

import csv
from pathlib import Path

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.ml.classifier import load_classes
from app.models import Food, Nutrition
from app.models.nutrition import FIELDS


def main() -> None:
    path = get_settings().food_classes_path
    if not Path(path).is_file():
        raise SystemExit(f"ไม่พบ {path}")
    classes = load_classes(path)

    with SessionLocal() as db:
        for item in classes:
            keys = ("food_id", "class_code", "food_name_th", "food_name_en")
            db.merge(Food(**{k: item[k] for k in keys}))
        db.flush()

        count = 0
        csv_path = Path("data/nutrition.csv")
        if csv_path.is_file():
            with csv_path.open(encoding="utf-8-sig", newline="") as file:
                for row in csv.DictReader(file):
                    source = (row.get("source") or "").strip()
                    if not source:  # ไม่มีแหล่งยืนยัน: ไม่นำเข้าตัวเลข
                        print(f"ข้าม food_id {row['food_id']}: ไม่มี source")
                        continue
                    numbers = {
                        k: float(row[k]) if (row.get(k) or "").strip() else None
                        for k in ("serving_size_g", *FIELDS)
                    }
                    db.merge(Nutrition(food_id=int(row["food_id"]), source=source, **numbers))
                    count += 1
        db.commit()
    print(f"นำเข้าอาหาร {len(classes)} รายการ, โภชนาการ {count} รายการ")


if __name__ == "__main__":
    main()
