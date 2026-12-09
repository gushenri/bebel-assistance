"""Ponto de entrada HTTP da Bebel."""

from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field, field_validator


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


app = FastAPI(
    title="Bebel API",
    description="API local da assistente pessoal Bebel.",
    version="0.1.0",
)


@app.get("/health", response_model=HealthResponse, tags=["health"])
async def health() -> HealthResponse:
    """Confirma que a API responde; não verifica integrações externas."""
    return HealthResponse()


@app.post("/messages", response_model=MessageResponse, tags=["messages"])
async def receive_message(payload: MessageRequest) -> MessageResponse:
    """Valida e confirma o recebimento, sem salvar ou executar a mensagem."""
    return MessageResponse()
