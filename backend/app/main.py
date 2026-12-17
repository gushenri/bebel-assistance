"""Ponto de entrada HTTP da Bebel."""

from typing import Literal

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from app.integrations import ollama_client
from app.config import AISettings, load_ai_settings
from app.integrations.openai_client import AIServiceError, generate_reply


class HealthResponse(BaseModel):
    """Contrato público da verificação de funcionamento do processo."""

    status: Literal["ok"] = "ok"


class MessageRequest(BaseModel):
    """Texto recebido; o limite conta os caracteres antes de qualquer alteração."""

    model_config = ConfigDict(extra="forbid")

    message: str = Field(
        strict=True,
        min_length=1,
        max_length=4000,
        description="Texto de 1 a 4.000 caracteres, com conteúdo além de espaços.",
        examples=["Bebel, organize minhas tarefas"],
    )

    @field_validator("message")
    @classmethod
    def reject_blank_message(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("A mensagem deve conter texto além de espaços.")
        return value


class MessageResponse(BaseModel):
    """Confirma recebimento sem indicar processamento por IA ou persistência."""

    status: Literal["received"] = "received"
    detail: str = "Mensagem recebida. A IA ainda não está conectada."
    ai_enabled: Literal[False] = False


class AIMessageResponse(BaseModel):
    """Texto real do modelo e consumo informado pelo provedor."""

    status: Literal["replied"] = "replied"
    reply: str
    ai_enabled: Literal[True] = True
    model: str
    input_tokens: int | None
    output_tokens: int | None


def get_ai_settings() -> AISettings:
    try:
        return load_ai_settings()
    except ValidationError:
        raise HTTPException(503, "Configuração de IA inválida no servidor.") from None


app = FastAPI(
    title="Bebel API",
    description="API local da assistente pessoal Bebel.",
    version="0.1.0",
)


@app.get("/health", response_model=HealthResponse, tags=["health"])
async def health() -> HealthResponse:
    """Confirma que a API responde; não verifica integrações externas."""
    return HealthResponse()


@app.post(
    "/messages",
    response_model=MessageResponse | AIMessageResponse,
    tags=["messages"],
    responses={
        502: {"description": "Falha ou resposta incompleta do provedor de IA."},
        503: {"description": "Configuração inválida, conexão, autenticação ou cota."},
        504: {"description": "Tempo de espera da IA excedido."},
    },
)
async def receive_message(
    payload: MessageRequest, settings: AISettings = Depends(get_ai_settings)
) -> MessageResponse | AIMessageResponse:
    """Confirma recebimento offline ou consulta a IA, quando habilitada no servidor."""
    if not settings.enabled:
        return MessageResponse()
    if settings.tools_enabled and settings.provider != "ollama":
        raise HTTPException(503, "Ferramentas disponíveis apenas com o provedor local Ollama.")
    try:
        provider = ollama_client.generate_reply if settings.provider == "ollama" else generate_reply
        completion = await provider(payload.message, settings)
    except AIServiceError as exc:
        raise HTTPException(exc.status_code, exc.detail) from None
    return AIMessageResponse(
        reply=completion.text,
        model=completion.model,
        input_tokens=completion.input_tokens,
        output_tokens=completion.output_tokens,
    )
