
import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.audit import store


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        store, "DB_PATH", tmp_path / "api_test.db"
    )

    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200


def test_new_call_returns_200(client):
    response = client.post("/analyze", json={
        "call_id": "API-001",
        "transcript": "Agent: Hello, welcome."
    })

    assert response.status_code == 200
    assert response.json()["audit_created"] is True


def test_same_call_same_transcript_returns_existing(client):
    payload = {
        "call_id": "API-002",
        "transcript": "Agent: Hello, welcome."
    }

    first = client.post("/analyze", json=payload)
    second = client.post("/analyze", json=payload)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["audit_created"] is True
    assert second.json()["audit_created"] is False


def test_same_call_different_transcript_returns_409(client):
    client.post("/analyze", json={
        "call_id": "API-003",
        "transcript": "Agent: Hello."
    })

    response = client.post("/analyze", json={
        "call_id": "API-003",
        "transcript": "Agent: I guarantee financial returns."
    })

    assert response.status_code == 409
