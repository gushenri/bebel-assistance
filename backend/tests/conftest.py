"""Testes isolados de credenciais locais e sem acesso real à OpenAI."""

import pytest

from app.integrations import openai_client


@pytest.fixture(autouse=True)
def isolate_ai_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in (
        "BEBEL_CALENDAR_SOURCE", "BEBEL_TOOLS_ENABLED", "BEBEL_AI_PROVIDER", "OPENAI_API_KEY", "OPENAI_MODEL", "BEBEL_AI_ENABLED",
        "BEBEL_MAX_OUTPUT_TOKENS", "BEBEL_AI_TIMEOUT_SECONDS",
    ):
        monkeypatch.delenv(name, raising=False)

    def block_client(**kwargs):
        pytest.fail("Uma chamada de IA foi tentada sem transporte simulado.")

    monkeypatch.setattr(openai_client, "AsyncOpenAI", block_client)
