"""SDK real com transporte simulado: nenhum segredo ou consumo externo."""

import asyncio
import json
import logging

import httpx2
import pytest
from httpx import ASGITransport, AsyncClient
from openai import AsyncOpenAI

from app.config import AISettings
from app.integrations import openai_client
from app.main import app


def send_message(payload: dict | None = None):
    async def request():
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://testserver"
        ) as client:
            return await client.post("/messages", json=payload or {"message": "Olá"})

    return asyncio.run(request())


def provider_response(text="Olá!", status="completed", usage=True):
    return {
        "id": "resp_test", "object": "response", "created_at": 1,
        "status": status, "model": "test-model",
        "output": [{
            "id": "msg_test", "type": "message", "role": "assistant",
            "status": "completed",
            "content": [{"type": "output_text", "text": text, "annotations": []}],
        }],
        "usage": {
            "input_tokens": 20, "output_tokens": 5, "total_tokens": 25,
            "input_tokens_details": {"cached_tokens": 0},
            "output_tokens_details": {"reasoning_tokens": 0},
        } if usage else None,
    }


@pytest.fixture
def fake_provider(monkeypatch):
    monkeypatch.setenv("BEBEL_AI_ENABLED", "true")
    monkeypatch.setenv("OPENAI_API_KEY", "fake-key-for-tests-only")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")
    state = {"calls": [], "body": provider_response(), "status": 200, "error": None}

    async def handler(request):
        state["calls"].append(json.loads(request.content))
        if state["error"] == "timeout":
            raise httpx2.ReadTimeout("private-error", request=request)
        if state["error"] == "connection":
            raise httpx2.ConnectError("private-error", request=request)
        if state["error"] == "slow":
            await asyncio.sleep(2)
        return httpx2.Response(state["status"], json=state["body"])

    def factory(**kwargs):
        state["options"] = kwargs
        return AsyncOpenAI(
            **kwargs, http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(handler))
        )

    monkeypatch.setattr(openai_client, "AsyncOpenAI", factory)
    return state


def test_enabled_ai_returns_text_and_usage(fake_provider, caplog):
    caplog.set_level(logging.INFO, logger=openai_client.__name__)
    response = send_message({"message": "private-user-message"})

    assert response.status_code == 200
    assert response.json() == {
        "status": "replied", "reply": "Olá!", "ai_enabled": True,
        "model": "test-model", "input_tokens": 20, "output_tokens": 5,
    }
    assert len(fake_provider["calls"]) == 1
    sent = fake_provider["calls"][0]
    assert sent["input"] == "private-user-message"
    assert sent["model"] == "test-model"
    assert sent["max_output_tokens"] == 256
    assert sent["store"] is False
    assert "tools" not in sent and "previous_response_id" not in sent
    assert fake_provider["options"]["max_retries"] == 0
    assert fake_provider["options"]["timeout"] == 20
    assert fake_provider["options"]["base_url"] == "https://api.openai.com/v1"
    assert "input_tokens=20" in caplog.text
    assert "private-user-message" not in caplog.text
    assert "fake-key-for-tests-only" not in caplog.text


def test_disabled_mode_never_calls_provider(fake_provider, monkeypatch):
    monkeypatch.setenv("BEBEL_AI_ENABLED", "false")
    response = send_message()
    assert response.status_code == 200
    assert response.json()["ai_enabled"] is False
    assert fake_provider["calls"] == []


@pytest.mark.parametrize("missing", ["OPENAI_API_KEY", "OPENAI_MODEL"])
def test_missing_configuration_blocks_call(fake_provider, monkeypatch, missing):
    monkeypatch.delenv(missing)
    response = send_message()
    assert response.status_code == 503
    assert fake_provider["calls"] == []


@pytest.mark.parametrize("name,value", [
    ("BEBEL_AI_ENABLED", "invalid"), ("BEBEL_MAX_OUTPUT_TOKENS", "0"),
    ("BEBEL_MAX_OUTPUT_TOKENS", "1025"), ("BEBEL_AI_TIMEOUT_SECONDS", "0"),
    ("BEBEL_AI_TIMEOUT_SECONDS", "61"),
])
def test_invalid_configuration_is_sanitized(fake_provider, monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    response = send_message()
    assert response.status_code == 503
    assert response.json() == {"detail": "Configuração de IA inválida no servidor."}
    assert fake_provider["calls"] == []


@pytest.mark.parametrize("upstream,expected", [(401, 503), (429, 503), (500, 502), (400, 502)])
def test_provider_errors_are_sanitized_and_not_retried(fake_provider, upstream, expected):
    fake_provider["status"] = upstream
    fake_provider["body"] = {"error": {"message": "private-error", "type": "test"}}
    response = send_message()
    assert response.status_code == expected
    assert "private-error" not in response.text
    assert "fake-key" not in response.text
    assert len(fake_provider["calls"]) == 1


@pytest.mark.parametrize("error,expected", [("timeout", 504), ("connection", 503), ("slow", 504)])
def test_network_failures_and_overall_deadline(fake_provider, monkeypatch, error, expected):
    monkeypatch.setenv("BEBEL_AI_TIMEOUT_SECONDS", "1")
    fake_provider["error"] = error
    response = send_message()
    assert response.status_code == expected
    assert len(fake_provider["calls"]) == 1


@pytest.mark.parametrize("text,status", [("", "completed"), ("  ", "completed"), ("Parcial", "incomplete")])
def test_empty_or_incomplete_output_is_not_reported_as_success(fake_provider, text, status):
    fake_provider["body"] = provider_response(text=text, status=status)
    assert send_message().status_code == 502


def test_missing_usage_is_not_invented(fake_provider):
    fake_provider["body"] = provider_response(usage=False)
    data = send_message().json()
    assert data["input_tokens"] is None and data["output_tokens"] is None


def test_invalid_input_never_reaches_provider(fake_provider):
    assert send_message({"message": " "}).status_code == 422
    assert fake_provider["calls"] == []


def test_secret_is_redacted_in_settings_repr():
    assert "fake-secret" not in repr(AISettings(api_key="fake-secret"))
