# คู่มือเชื่อมต่อ Backend: AI Food Scanner

## 0. เปิด Backend (ทุกฝ่าย)

ต้องมี Docker Desktop (เปิดไว้) คำสั่งใช้กับ Command Prompt บน Windows

```bat
cd backend
copy .env.example .env
docker compose up -d --build
```

ถ้ามี `.env` อยู่แล้ว ให้ข้าม `copy`

- Base URL: `http://localhost:8000/api/v1`
- Swagger UI: `http://localhost:8000/docs`

ถ้ายังไม่มีโมเดล `/health` และ `/predict` จะตอบ `503 MODEL_NOT_READY`
ถ้ายังไม่ได้นำเข้าอาหาร `/foods` จะได้รายการว่าง

---

# ส่วนที่ 1: Frontend

## ตั้งค่า

ไฟล์ `.env` ของ Vite:

```env
VITE_API_URL=http://localhost:8000/api/v1
```

Backend อนุญาต origin `http://localhost:5173` ถ้าใช้ที่อยู่อื่น ให้แก้ `CORS_ORIGINS` ใน `backend/.env`
(คั่นหลายค่าด้วย `,` และไม่ใส่ path เช่น `https://username.github.io`) แล้วรัน `docker compose up -d`

## Endpoint

| Method | Path | ส่งอะไร |
|---|---|---|
| POST | `/predict` | multipart ฟิลด์ `image` |
| GET | `/foods?search=` | ไม่บังคับ `search` |
| GET | `/foods/{food_id}?portion_size=` | `small`, `normal` (ค่าเริ่มต้น), `large` |
| POST | `/history` | header `X-Client-Id` + JSON |
| GET | `/history?limit=&offset=` | header `X-Client-Id` |
| POST | `/feedback` | JSON |
| GET | `/health` | ไม่มี |

## ตัวอย่างโค้ด

```js
const API = import.meta.env.VITE_API_URL;

// ใช้แยกประวัติของแต่ละเบราว์เซอร์ (ไม่ใช่ระบบ Login)
function getClientId() {
  let id = localStorage.getItem("client_id");
  if (!id) {
    id = crypto.randomUUID(); // ใช้ได้บน localhost หรือ HTTPS
    localStorage.setItem("client_id", id);
  }
  return id;
}

async function request(path, options) {
  const res = await fetch(`${API}${path}`, options);
  const body = await res.json();
  if (!res.ok) throw body.error; // { code, message, details }
  return body;
}

export function predict(file) {
  const form = new FormData();
  form.append("image", file);
  // ไม่ต้องตั้ง Content-Type เอง
  return request("/predict", { method: "POST", body: form });
}

export const getFood = (foodId, size = "normal") =>
  request(`/foods/${foodId}?portion_size=${size}`);

export const saveHistory = (predictionId, foodId, size) =>
  request("/history", {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Client-Id": getClientId() },
    body: JSON.stringify({
      prediction_id: predictionId,
      food_id: foodId,
      portion_size: size,
      consumed_at: new Date().toISOString(),
    }),
  });

export const getHistory = () =>
  request("/history", { headers: { "X-Client-Id": getClientId() } });

export const sendFeedback = (data) =>
  request("/feedback", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
    // { prediction_id, is_correct, corrected_food_id, comment }
  });
```

## ลำดับการใช้งาน

1. `predict(file)` แล้วแสดง 3 เมนูจาก `predictions`
2. ผู้ใช้เลือกเมนูและขนาด
3. `getFood(foodId, size)` แล้วแสดง `adjusted_nutrition`
4. ผู้ใช้ยืนยัน แล้ว `saveHistory(...)`

## ข้อควรระวัง

- `confidence` มีค่า 0–1 ต้องคูณ 100 ก่อนแสดงเป็น %
- ถ้า `is_low_confidence` เป็น `true` ให้แสดงคำเตือน
- ค่าโภชนาการอาจเป็น `null` และ `nutrition_status` เป็น `missing` ให้แสดง "ไม่พบข้อมูลโภชนาการที่ยืนยันแล้ว" ห้ามแสดงเป็น 0
- ใช้ `adjusted_nutrition` ได้เลย ไม่ต้องคูณซ้ำ
- `prediction_id` หนึ่งค่าบันทึกประวัติได้ครั้งเดียว
- ถ้า `is_correct` เป็น `true` ต้องให้ `corrected_food_id` เป็น `null`
- รับภาพ JPEG, PNG, WebP ไม่เกิน 5 MB และไม่เกิน 40 ล้านพิกเซล (HEIC ใช้ไม่ได้)

## Error

```json
{ "error": { "code": "INVALID_IMAGE", "message": "...", "details": null } }
```

| Status | Code |
|---|---|
| 400 | `INVALID_IMAGE` |
| 404 | `FOOD_NOT_FOUND`, `PREDICTION_NOT_FOUND` |
| 409 | `DUPLICATE_HISTORY` |
| 413 | `FILE_TOO_LARGE` |
| 415 | `UNSUPPORTED_MEDIA_TYPE` |
| 422 | `VALIDATION_ERROR` |
| 500 | `INTERNAL_SERVER_ERROR` |
| 503 | `MODEL_NOT_READY`, `DATABASE_UNAVAILABLE` |

---

# ส่วนที่ 2: AI Model

## ไฟล์ที่ต้องส่ง

| ไฟล์ | วางที่ |
|---|---|
| `model.onnx` (และ `.onnx.data` ถ้ามี) | `backend/models/` |
| `food_classes.json` | `backend/data/` |
| `preprocessing_config.json` | `backend/data/` |

ไฟล์โมเดลถูกกันไม่ให้ขึ้น GitHub ให้ส่งทาง Google Drive

## ข้อกำหนดของโมเดล

- Input ตัวแรก: `float32` ขนาด `[1, 3, 224, 224]` ลำดับ RGB แบบ NCHW
- Output ตัวแรก: `[1, จำนวนคลาส]`
- มีอย่างน้อย 3 คลาส และจำนวนคลาสตรงกับ `food_classes.json`

## ตัวอย่าง Export จาก PyTorch

```python
model.eval().cpu()
torch.onnx.export(
    model,
    torch.randn(1, 3, 224, 224),
    "model.onnx",
    input_names=["input"],
    output_names=["logits"],
    opset_version=17,
    dynamo=False,
)
```

## food_classes.json

```json
{
  "version": "1.0",
  "classes": [
    {"food_id": 1, "class_index": 0, "class_code": "pad_thai", "food_name_th": "ผัดไทย", "food_name_en": "Pad Thai"}
  ]
}
```

- `class_index` ต้องตรงกับลำดับ output ของโมเดล (ตรวจจาก `train_dataset.class_to_idx`) เริ่มที่ 0 และไม่ข้ามเลข
- `food_id` ตกลงร่วมกับ Backend ห้ามซ้ำ และไม่ควรเปลี่ยนหลังนำเข้า Database แล้ว

## preprocessing_config.json

```json
{
  "resize_short_side": 256,
  "crop_size": 224,
  "mean": [0.485, 0.456, 0.406],
  "std": [0.229, 0.224, 0.225],
  "output_type": "logits"
}
```

Backend ทำตามลำดับ: หมุนตาม EXIF, แปลงเป็น RGB, ย่อด้านสั้นแบบ bilinear, ตัดกลาง, หาร 255, normalize
**ต้องตรงกับตอนฝึกและประเมินโมเดล**

`output_type` เป็น `logits` (Backend ทำ softmax ให้) หรือ `probabilities` (โมเดลทำ softmax แล้ว)

## Threshold

ส่งค่า MSP threshold (0–1) ที่หาจากชุด Validation และ OOD แล้วใส่ใน `backend/.env`:

```env
LOW_CONFIDENCE_THRESHOLD=ใส่ค่าที่ได้
```

ถ้าเว้นว่าง `is_low_confidence` จะเป็น `true` ทุกครั้ง

## นำเข้าและทดสอบ

```bat
docker compose up -d --force-recreate api
docker compose exec api .venv/bin/python -m scripts.seed_foods
curl http://localhost:8000/api/v1/health
curl -X POST http://localhost:8000/api/v1/predict -F "image=@food.jpg"
```

`/health` ควรได้ `"status":"ok"` ถ้าได้ `not_loaded` ให้ดูสาเหตุด้วย `docker compose logs api`

ควรส่งภาพตัวอย่าง 3–5 ภาพพร้อมผลจากฝั่ง AI เพื่อเทียบว่าผ่าน Backend แล้วได้ผลใกล้เคียงกัน
