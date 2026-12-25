import io
import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_health_check(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "ok"


def test_unknown_route_returns_404_json(client):
    response = client.get("/api/does-not-exist")
    assert response.status_code == 404
    assert response.get_json()["error"] == "Not found"


def test_wrong_method_returns_405_json(client):
    response = client.post("/api/health")
    assert response.status_code == 405
    assert response.get_json()["error"] == "Method not allowed"


def test_upload_missing_file_returns_400(client):
    response = client.post("/api/documents/upload", data={}, content_type="multipart/form-data")
    assert response.status_code == 400
    assert "Missing file field" in response.get_json()["message"]


def test_upload_non_pdf_extension_returns_400(client):
    data = {"file": (io.BytesIO(b"hello world"), "notes.txt")}
    response = client.post("/api/documents/upload", data=data, content_type="multipart/form-data")
    assert response.status_code == 400
    assert "Only PDF files" in response.get_json()["message"]


def test_upload_empty_pdf_returns_400(client):
    data = {"file": (io.BytesIO(b""), "empty.pdf")}
    response = client.post("/api/documents/upload", data=data, content_type="multipart/form-data")
    assert response.status_code == 400
    assert "empty" in response.get_json()["message"].lower()


def test_upload_fake_pdf_header_returns_400(client):
    data = {"file": (io.BytesIO(b"not really a pdf"), "fake.pdf")}
    response = client.post("/api/documents/upload", data=data, content_type="multipart/form-data")
    assert response.status_code == 400
    assert "header" in response.get_json()["message"].lower()


def test_get_document_invalid_id_returns_400(client):
    response = client.get("/api/documents/not-a-valid-uuid")
    assert response.status_code == 400


def test_retrieve_invalid_id_returns_400(client):
    response = client.post(
        "/api/documents/bad-id/retrieve",
        json={"question": "Hello?"},
    )
    assert response.status_code == 400


def test_ask_invalid_document_id_returns_400(client):
    response = client.post(
        "/api/chat/ask",
        json={"document_id": "bad-id", "question": "How many leaves?"},
    )
    assert response.status_code == 400


def test_ask_missing_question_returns_400(client):
    valid_id = "a" * 32
    response = client.post(
        "/api/chat/ask",
        json={"document_id": valid_id, "question": "   "},
    )
    assert response.status_code == 400
