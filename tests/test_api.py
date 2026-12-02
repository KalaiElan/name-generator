from fastapi.testclient import TestClient

from app.main import app


def test_health():
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_home_page():
    response = TestClient(app).get("/")
    assert response.status_code == 200
    assert "NameCraft AI - Creative name generator" in response.text
