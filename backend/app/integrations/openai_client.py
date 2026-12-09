"""Uma chamada de texto, sem ferramentas, histórico ou retentativas automáticas."""

import asyncio
import logging
import time
from dataclasses import dataclass

from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AsyncOpenAI,
    AuthenticationError,
    OpenAIError,
    RateLimitError,
)

from app.config import AISettings

logger = logging.getLogger(__name__)

INSTRUCTIONS = (
    "Você é Bebel, uma assistente pessoal. Responda em português, com clareza. "
    "Nesta versão você apenas conversa, sem memória entre mensagens e sem acesso "
    "a ferramentas, contas, agenda ou dados externos. Não afirme ter realizado ações."
)


class AIServiceError(Exception):
    """Erro público controlado, sem detalhes privados do provedor."""

    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


@dataclass(frozen=True)
class Completion:
    text: str
    model: str
    input_tokens: int | None
    output_tokens: int | None


async def generate_reply(message: str, settings: AISettings) -> Completion:
    if not settings.enabled:
        raise AIServiceError(503, "A integração com IA está desativada.")
    if (
        settings.api_key is None
        or not settings.api_key.get_secret_value().strip()
        or not settings.model.strip()
    ):
        raise AIServiceError(503, "Configure a chave e o modelo da IA no ambiente do servidor.")

    started = time.monotonic()
    try:
        # Prazo global além do timeout de rede; nenhum retry automático com custo.
        async with asyncio.timeout(settings.timeout_seconds):
            async with AsyncOpenAI(
                api_key=settings.api_key.get_secret_value(),
                base_url="https://api.openai.com/v1",
                timeout=settings.timeout_seconds,
                max_retries=0,
            ) as client:
                response = await client.responses.create(
                    model=settings.model.strip(),
                    instructions=INSTRUCTIONS,
                    input=message,
                    max_output_tokens=settings.max_output_tokens,
                    store=False,
                )
        usage = response.usage
        logger.info(
            "ai_response status=%s duration_ms=%d input_tokens=%s output_tokens=%s",
            response.status,
            round((time.monotonic() - started) * 1000),
            usage.input_tokens if usage else None,
            usage.output_tokens if usage else None,
        )
        if (
            response.status != "completed"
            or not response.output_text.strip()
            or not response.model
        ):
            raise AIServiceError(502, "A IA não retornou uma resposta de texto completa.")
        return Completion(
            text=response.output_text,
            model=response.model,
            input_tokens=usage.input_tokens if usage else None,
            output_tokens=usage.output_tokens if usage else None,
        )
    except (APITimeoutError, TimeoutError):
        raise AIServiceError(504, "A IA excedeu o tempo de espera. Nenhuma repetição automática foi feita.") from None
    except AuthenticationError:
        raise AIServiceError(503, "Não foi possível autenticar a IA. Verifique a configuração do servidor.") from None
    except RateLimitError:
        raise AIServiceError(503, "A IA está indisponível por limite de uso ou cota.") from None
    except APIConnectionError:
        raise AIServiceError(503, "Não foi possível conectar ao provedor de IA.") from None
    except (APIStatusError, OpenAIError):
        raise AIServiceError(502, "O provedor de IA não conseguiu atender à solicitação.") from None
