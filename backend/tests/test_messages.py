"""Contrato HTTP da entrada de mensagens, incluindo limites e erros."""

import asyncio

import pytest
from httpx import ASGITransport, AsyncClient, Response

from app.main import app


def post_message(payload: object) -> Response:
    async def request() -> Response:
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://testserver"
        ) as client:
            return await client.post("/messages", json=payload)

    return asyncio.run(request())


@pytest.mark.parametrize("message", ["Olá, Bebel! 👋", "a", "a" * 4000])
def test_message_receipt_is_explicitly_without_ai(message: str) -> None:
    response = post_message({"message": message})

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {
        "status": "received",
        "detail": "Mensagem recebida. A IA ainda não está conectada.",
        "ai_enabled": False,
    }


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"message": ""},
        {"message": " \t\n"},
        {"message": "\u00a0\u2003"},
        {"message": "a" * 4001},
        {"message": " " * 4000 + "a"},
        {"message": None},
        {"message": 123},
        {"message": True},
        {"message": ["texto"]},
        {"message": {"text": "texto"}},
        {"message": "Olá", "ai_enabled": True},
        ["texto"],
    ],
    ids=[
        "missing", "empty", "whitespace", "unicode-whitespace", "too-long",
        "raw-length", "null", "number", "boolean", "list-value", "object-value",
        "unknown-field", "array-body",
    ],
)
def test_invalid_message_returns_validation_error(payload: object) -> None:
    response = post_message(payload)

    assert response.status_code == 422
    assert response.json()["detail"]


def test_malformed_json_returns_validation_error() -> None:
    async def request() -> Response:
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://testserver"
        ) as client:
            return await client.post(
                "/messages",
                content='{"message":',
                headers={"Content-Type": "application/json"},
            )

    response = asyncio.run(request())

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "json_invalid"
