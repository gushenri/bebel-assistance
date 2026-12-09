"""Verifica o contrato HTTP público, sem abrir porta de rede."""

import asyncio

from httpx import ASGITransport, AsyncClient, Response

from app.main import app


def test_health_returns_successful_json() -> None:
    async def request_health() -> Response:
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://testserver"
        ) as client:
            return await client.get("/health")

    response = asyncio.run(request_health())

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {"status": "ok"}
