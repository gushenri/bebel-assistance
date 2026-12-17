"""Configuração explícita pelo ambiente, sem ler arquivos de credenciais."""

import os
from typing import Literal

from pydantic import BaseModel, Field, SecretStr


class AISettings(BaseModel):
    enabled: bool = False
    tools_enabled: bool = False
    provider: Literal["openai", "ollama"] = "openai"
    api_key: SecretStr | None = None
    model: str = ""
    max_output_tokens: int = Field(default=256, ge=16, le=1024)
    timeout_seconds: float = Field(default=20, ge=1, le=60)


def load_ai_settings() -> AISettings:
    """Não ativa chamadas apenas por existir uma chave na máquina."""
    fields = {
        "enabled": "BEBEL_AI_ENABLED",
        "tools_enabled": "BEBEL_TOOLS_ENABLED",
        "provider": "BEBEL_AI_PROVIDER",
        "api_key": "OPENAI_API_KEY",
        "model": "OPENAI_MODEL",
        "max_output_tokens": "BEBEL_MAX_OUTPUT_TOKENS",
        "timeout_seconds": "BEBEL_AI_TIMEOUT_SECONDS",
    }
    values = {field: os.environ[env] for field, env in fields.items() if env in os.environ}
    return AISettings.model_validate(values)
