# คู่มือเชื่อมต่อ Backend

## เปิด Backend

เปิด Docker Desktop แล้วรันใน cmd

```bat
cd backend
copy .env.example .env
docker compose up -d --build
```

มี `.env` แล้วให้ข้าม `copy`

- API: `http://localhost:8000/api/v1`
- ทดลองเรียก API: `http://localhost:8000/docs`

## Frontend

| Method | Path | ส่งอะไร |
|---|---|---|
| POST | `/predict` | form-data ฟิลด์ `image` (JPEG, PNG, WebP ไม่เกิน 5 MB) |
| GET | `/foods` | `?search=` (ไม่บังคับ) |
| GET | `/foods/{food_id}` | `?portion_size=small/normal/large` |
| POST | `/history` | `prediction_id`, `food_id`, `portion_size`, `consumed_at` |
| GET | `/history` | ไม่มี |
| POST | `/feedback` | `prediction_id`, `is_correct`, `corrected_food_id`, `comment` |

- `/history` ต้องส่ง header `X-Client-Id` เป็น UUID (สร้างครั้งเดียวแล้วเก็บไว้)
- `consumed_at` ต้องมี timezone เช่น `2026-12-30T12:00:00+07:00`
- `confidence` เป็น 0–1 และถ้า `is_low_confidence` เป็น `true` ให้แสดงคำเตือน
- โภชนาการที่เป็น `null` ให้แสดง "ไม่มีข้อมูล" ห้ามแสดงเป็น 0
- Error อยู่ใน `error.code` และ `error.message`
- ถ้า Frontend ไม่ได้รันที่ `http://localhost:5173` ให้แก้ `CORS_ORIGINS` ใน `.env`

## AI

ส่งไฟล์ตามนี้ (ดูรูปแบบจากไฟล์ `.example.json` ใน `backend/data/`)

| ไฟล์ | วางที่ |
|---|---|
| `model.onnx` (และ `.onnx.data` ถ้ามี) | `backend/models/` |
| `food_classes.json` | `backend/data/` |
| `preprocessing_config.json` | `backend/data/` |

- Input: `float32` `[1, 3, 224, 224]` (RGB, NCHW) / Output: `[1, จำนวนคลาส]`
- `class_index` ต้องตรงกับลำดับ output ของโมเดล
- preprocessing ต้องตรงกับตอนฝึก
- `output_type` ระบุ `logits` หรือ `probabilities`
- ใส่ threshold ที่ `LOW_CONFIDENCE_THRESHOLD` ใน `.env`
- `model.onnx` ไม่ขึ้น GitHub ให้ส่งทาง Google Drive

วางไฟล์แล้วรัน

```bat
docker compose up -d --force-recreate api
docker compose exec api .venv/bin/python -m scripts.seed_foods
curl http://localhost:8000/api/v1/health
```

ได้ `"status":"ok"` คือพร้อมใช้ ถ้าไม่ได้ให้ดู `docker compose logs api`
