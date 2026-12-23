from fastapi.testclient import TestClient

from app.conversation.service.conversation_service_dep import get_conversation_service
from main import app


def test_unknown_route_returns_enveloped_404(client):
    response = client.get("/api/v1/does-not-exist")

    assert response.status_code == 404
    assert response.json() == {"message": "Not Found", "data": None}


def test_wrong_method_returns_enveloped_405_with_allow_header(client):
    response = client.patch(
        "/api/v1/conversations/22222222-2222-2222-2222-222222222222"
    )

    assert response.status_code == 405
    assert response.json() == {"message": "Method Not Allowed", "data": None}
    assert "allow" in response.headers


def test_unhandled_error_returns_generic_500():
    class FailingService:
        def get_conversations(self, page: int, size: int):
            raise RuntimeError("database password is hunter2")

    app.dependency_overrides[get_conversation_service] = FailingService
    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            response = client.get("/api/v1/conversations/")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 500
    assert response.json() == {"message": "Internal server error", "data": None}
    assert "hunter2" not in response.text
