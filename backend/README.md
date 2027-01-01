# AI Food Scanner: Backend

คำสั่งใช้กับ Command Prompt บน Windows ต้องมี uv และ Docker Desktop (เปิดไว้ก่อน)

## รันตอนพัฒนา

```bat
uv sync
copy .env.example .env
docker compose up -d --wait db
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --port 8000
```

ถ้ามี `.env` แล้ว ให้ข้าม `copy`

## รันทั้งหมดด้วย Docker

```bat
docker compose up -d --build
```

ปิด server ที่รันด้วย uv ก่อน เพราะใช้ port 8000 เหมือนกัน

## เพิ่มข้อมูลและโมเดล

| ไฟล์ | ตัวอย่าง |
|---|---|
| `data/food_classes.json` | `data/food_classes.example.json` |
| `data/preprocessing_config.json` | `data/preprocessing_config.example.json` |
| `data/nutrition.csv` (ต้องมี source) | `data/nutrition.example.csv` |
| `models/model.onnx` | รับจากฝั่ง AI |

ไฟล์ตัวอย่างไม่ใช่ข้อมูลจริง ต้องให้ฝั่ง AI ยืนยันก่อนใช้

```bat
uv run python -m scripts.seed_foods
```

รันด้วย Docker: `docker compose exec api .venv/bin/python -m scripts.seed_foods`
แล้ว restart server เพื่อโหลดโมเดล (`docker compose restart api`)

ตั้ง `LOW_CONFIDENCE_THRESHOLD` ใน `.env` เมื่อได้ค่าจากฝั่ง AI
ถ้าไม่ตั้ง `is_low_confidence` จะเป็น `true` ทุกครั้ง

## API

Swagger UI: http://localhost:8000/docs

`/history` ต้องส่ง header `X-Client-Id` เป็น UUID

ตัวอย่าง body ของ `POST /api/v1/history`:

```json
{"prediction_id": "pred_...", "food_id": 1, "portion_size": "normal", "consumed_at": "2026-12-30T12:00:00+07:00"}
```

## ส่วนที่ต่างจาก API Contract v1.0

- `portion_size` ใน `POST /history` และ query ของ `GET /foods/{food_id}`
- `serving_size_g`, `multiplier`, `adjusted_nutrition` ใน Response
- `GET /history` รองรับ `limit`, `offset`
- Header `X-Client-Id`
- `409 DUPLICATE_HISTORY`
- `POST /history` และ `POST /feedback` ตอบ `201`
- `/health` ตอบ `503` เมื่อไม่พร้อม

## ทดสอบ

```bat
uv run pytest
```
