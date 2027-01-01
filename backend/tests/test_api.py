from io import BytesIO
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import get_db
from app.main import app
from app.models import Base, Food, Nutrition


class FakeClassifier:
    """ใช้เฉพาะใน test"""

    def predict(self, image):
        return [(1, 0.7), (2, 0.2), (3, 0.1)]


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(engine, expire_on_commit=False)
    with Session() as db:
        for i in (1, 2, 3):
            db.add(Food(food_id=i, class_code=f"c{i}", food_name_th=f"อาหาร{i}", food_name_en=f"Food{i}"))
        # ตัวเลขสมมติสำหรับ test เท่านั้น
        db.add(Nutrition(food_id=1, calories_kcal=100, protein_g=10, carbohydrates_g=20, fat_g=4))
        db.commit()

    def override():
        with Session() as db:
            yield db

    app.dependency_overrides[get_db] = override
    app.state.model = FakeClassifier()
    yield TestClient(app)
    app.dependency_overrides.clear()
    app.state.model = None


def png():
    buffer = BytesIO()
    Image.new("RGB", (300, 260)).save(buffer, "PNG")
    return buffer.getvalue()


def send(client, data):
    return client.post("/api/v1/predict", files={"image": ("a.png", data, "image/png")})


def test_foods(client):
    assert client.get("/api/v1/foods?search=food2").json()["total"] == 1
    body = client.get("/api/v1/foods/1?portion_size=large").json()
    assert body["nutrition"]["calories_kcal"] == 100
    assert body["adjusted_nutrition"]["calories_kcal"] == 135
    missing = client.get("/api/v1/foods/2").json()
    assert missing["nutrition_status"] == "missing"
    assert missing["adjusted_nutrition"]["fat_g"] is None
    assert client.get("/api/v1/foods/99").json()["error"]["code"] == "FOOD_NOT_FOUND"


def test_predict_history_feedback(client):
    prediction = send(client, png())
    assert prediction.status_code == 200
    assert len(prediction.json()["predictions"]) == 3
    pid = prediction.json()["prediction_id"]

    headers = {"X-Client-Id": str(uuid4())}
    payload = {"prediction_id": pid, "food_id": 1, "portion_size": "small",
               "consumed_at": "2026-12-30T12:00:00+07:00"}
    assert client.post("/api/v1/history", json=payload, headers=headers).status_code == 201
    assert client.post("/api/v1/history", json=payload, headers=headers).status_code == 409
    history = client.get("/api/v1/history", headers=headers).json()
    assert history["items"][0]["adjusted_nutrition"]["calories_kcal"] == 75
    other = client.get("/api/v1/history", headers={"X-Client-Id": str(uuid4())}).json()
    assert other["total"] == 0

    feedback = {"prediction_id": pid, "is_correct": False, "corrected_food_id": 3}
    assert client.post("/api/v1/feedback", json=feedback).status_code == 201
    assert client.post("/api/v1/feedback", json={**feedback, "is_correct": True}).status_code == 422


@pytest.mark.parametrize(
    "data, status",
    [(b"not an image", 400), (b"0" * (5 * 1024 * 1024 + 1), 413)],
)
def test_bad_upload(client, data, status):
    assert send(client, data).status_code == status


def test_model_not_ready(client):
    app.state.model = None
    assert send(client, png()).json()["error"]["code"] == "MODEL_NOT_READY"
