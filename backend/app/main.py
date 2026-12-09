"""Ponto de entrada HTTP da Bebel."""

from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Contrato público da verificação de funcionamento do processo."""

    status: Literal["ok"] = "ok"


app = FastAPI(
    title="Bebel API",
    description="API local da assistente pessoal Bebel.",
    version="0.1.0",
)


@app.get("/health", response_model=HealthResponse, tags=["health"])
async def health() -> HealthResponse:
    """Confirma que a API responde; não verifica integrações externas."""
    return HealthResponse()
