import pytest
from fastapi.testclient import TestClient

from app.api.v1 import health
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_model():
    app.state.model = None
    yield
    app.state.model = None


def test_health_ok(monkeypatch):
    monkeypatch.setattr(health, "check_database", lambda: True)
    app.state.model = object()
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected", "model": "loaded"}


@pytest.mark.parametrize(
    "database_ok, code", [(False, "DATABASE_UNAVAILABLE"), (True, "MODEL_NOT_READY")]
)
def test_health_not_ready(monkeypatch, database_ok, code):
    monkeypatch.setattr(health, "check_database", lambda: database_ok)
    response = client.get("/api/v1/health")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == code


def test_unknown_route_uses_error_format():
    response = client.get("/api/v1/unknown")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "INVALID_REQUEST"
