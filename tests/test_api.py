"""Automated integration tests for Flask backend endpoints."""

import pytest

from app import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_home_page_renders(client) -> None:
    resp = client.get("/")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "CampusQuery" in html
    assert "Aurelia Institute of Technology" in html


def test_health_endpoint(client) -> None:
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert data["status"] == "ok"
    assert data["app"] == "CampusQuery"
    assert data["categories_count"] == 15
    assert data["total_intents"] >= 75


def test_categories_endpoint(client) -> None:
    resp = client.get("/api/categories")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert len(data["categories"]) == 15
    for cat in data["categories"]:
        assert cat["category"]
        assert cat["category_name"]
        assert len(cat["sample_questions"]) >= 1


def test_suggestions_endpoint(client) -> None:
    resp = client.get("/api/suggestions")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert len(data["welcome_cards"]) == 6
    assert len(data["common_questions"]) >= 4


def test_chat_endpoint_valid_and_followup(client) -> None:
    r1 = client.post("/api/chat", json={"message": "What departments are available?"})
    assert r1.status_code == 200
    d1 = r1.get_json()
    assert d1["success"] is True
    assert d1["category"] == "departments"
    assert d1["intent"] == "available_departments"
    assert d1["session_id"]
    assert isinstance(d1["suggestions"], list)

    r2 = client.post(
        "/api/chat",
        json={"message": "Tell me about IT.", "session_id": d1["session_id"]},
    )
    assert r2.status_code == 200
    d2 = r2.get_json()
    assert d2["intent"] == "department_it"


def test_chat_reset_endpoint(client) -> None:
    r1 = client.post("/api/chat", json={"message": "Does the college provide hostel facilities?"})
    sid = r1.get_json()["session_id"]

    reset = client.post("/api/chat/reset", json={"session_id": sid})
    assert reset.status_code == 200
    assert reset.get_json()["success"] is True


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"message": ""},
        {"message": "    "},
        {"message": 123},
        {"message": "a" * 501},
    ],
)
def test_chat_endpoint_rejects_invalid_messages(client, payload) -> None:
    resp = client.post("/api/chat", json=payload)
    assert resp.status_code == 400
    data = resp.get_json()
    assert data["success"] is False
    assert data["error"]


def test_chat_endpoint_rejects_non_json(client) -> None:
    resp = client.post("/api/chat", data="hello", content_type="text/plain")
    assert resp.status_code == 400
    assert resp.get_json()["success"] is False


def test_api_error_handlers(client) -> None:
    resp_405 = client.get("/api/chat")
    assert resp_405.status_code == 405
    assert resp_405.get_json()["success"] is False

    resp_404 = client.get("/api/nonexistent")
    assert resp_404.status_code == 404
    assert resp_404.get_json()["success"] is False
