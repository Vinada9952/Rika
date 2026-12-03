import pytest

from rika import server


@pytest.fixture()
def client():
    return server.create_app().test_client()


def test_roundtrip(client):
    conversation = [{"role": "system", "content": "x"}, 0]
    assert client.post("/setConversation", json=conversation).get_json() == {"status": "succes"}
    assert client.get("/getConversation").get_json() == conversation


@pytest.mark.parametrize("payload", ["texte", {"a": 1}, [object.__name__], [[1]], 12])
def test_invalid_payload_is_rejected(client, payload):
    assert client.post("/setConversation", json=payload).status_code == 400


def test_too_many_messages_are_rejected(client):
    assert client.post("/setConversation", json=[0] * (server.MAX_MESSAGES + 1)).status_code == 400


def test_oversized_body_is_rejected():
    app = server.create_app()
    app.config["MAX_CONTENT_LENGTH"] = 100
    response = app.test_client().post("/setConversation", json=["x" * 500])
    assert response.status_code == 413


def test_token_is_required_when_configured():
    client = server.create_app("secret").test_client()
    assert client.get("/getConversation").status_code == 401
    assert client.get("/getConversation", headers={"Authorization": "Bearer nope"}).status_code == 401
    assert client.get("/getConversation", headers={"Authorization": "Bearer secret"}).status_code == 200


def test_refuses_public_listen_without_token(monkeypatch):
    monkeypatch.setenv("RIKA_SERVER_HOST", "0.0.0.0")
    monkeypatch.delenv("RIKA_SERVER_TOKEN", raising=False)
    assert server.main() == 1
