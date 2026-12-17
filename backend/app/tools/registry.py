"""Despacho explícito: nenhuma descoberta de funções a partir do texto do modelo."""
from datetime import datetime

from app.tools import events, tasks
from app.tools.tasks import ToolError


def definitions() -> list[dict]:
    return [tasks.definition(), events.definition()]


def execute(name: str, arguments: dict, *, reference: datetime | None = None) -> dict:
    if name == 'listar_tarefas':
        return tasks.execute(name, arguments)
    if name == 'consultar_eventos':
        return events.execute(name, arguments, reference=reference)
    raise ToolError('Ferramenta não permitida.')
