"""Consulta somente leitura sobre dados fictícios imutáveis."""
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, ValidationError


class TaskFilters(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    categoria: Literal['acadêmica', 'pessoal', 'profissional'] | None = None
    status: Literal['pendente', 'concluída'] | None = None


@dataclass(frozen=True)
class Task:
    id: int
    titulo: str
    categoria: str
    status: str


TASKS = (
    Task(1, 'Revisar capítulo de Python', 'acadêmica', 'pendente'),
    Task(2, 'Organizar a estante', 'pessoal', 'pendente'),
    Task(3, 'Entregar exercício de HTTP', 'acadêmica', 'concluída'),
)


class ToolError(Exception):
    """Falha segura; não contém argumentos ou dados privados."""


def list_tasks(filters: TaskFilters) -> dict:
    return {'source': 'dados fictícios', 'tasks': [
        {'id': t.id, 'titulo': t.titulo, 'categoria': t.categoria, 'status': t.status}
        for t in TASKS
        if (filters.categoria is None or t.categoria == filters.categoria)
        and (filters.status is None or t.status == filters.status)
    ]}


# A lista permitida nunca é construída a partir de texto produzido pelo modelo.
REGISTRY = {'listar_tarefas': list_tasks}


def definition() -> dict:
    return {'type': 'function', 'function': {
        'name': 'listar_tarefas',
        'description': 'Consulta somente leitura de tarefas FICTÍCIAS. Combine filtros por categoria E status. Omitir um filtro ou usar null inclui todos os valores desse filtro.',
        'parameters': TaskFilters.model_json_schema(),
    }}


def execute(name: str, arguments: dict) -> dict:
    handler = REGISTRY.get(name)
    if handler is None:
        raise ToolError('Ferramenta não permitida.')
    try:
        filters = TaskFilters.model_validate(arguments)
    except ValidationError:
        raise ToolError('Argumentos da ferramenta inválidos.') from None
    try:
        return handler(filters)
    except Exception:
        raise ToolError('Falha ao consultar tarefas fictícias.') from None
