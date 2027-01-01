# AI Food Scanner: Backend

สถานะ: เตรียม Environment แล้ว ยังไม่มี API, Database หรือ Docker

## ติดตั้ง (ต้องมี uv)

```powershell
cd backend
uv sync
Copy-Item .env.example .env
```

## ตรวจสอบการติดตั้ง

```powershell
uv run python -c "import fastapi, sqlalchemy, onnxruntime; print('OK')"
```
