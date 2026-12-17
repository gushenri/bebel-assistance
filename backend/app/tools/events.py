"""Agenda simulada, somente leitura; não acessa Google ou credenciais."""
from dataclasses import dataclass
from datetime import date, datetime, time, timezone, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from app.tools.tasks import ToolError
from app import calendar_time


class EventQuery(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    data_inicio: str | None = Field(default=None, description='Data local inclusiva, YYYY-MM-DD.')
    data_fim: str | None = Field(default=None, description='Data local exclusiva, YYYY-MM-DD; máximo 31 dias após início.')
    data_fim_inclusiva: str | None = Field(default=None, description='Último dia solicitado, inclusive, YYYY-MM-DD. Para um único dia use a mesma data de início. Prefira este campo a data_fim.')
    periodo: calendar_time.RelativePeriod | None = Field(default=None, description='Use hoje, amanha ou esta_semana sem datas explícitas; calculado pelo código no fuso solicitado.')
    fuso: str = Field(default='America/Sao_Paulo', description='Nome IANA do fuso horário.')

    @field_validator('data_inicio', 'data_fim', 'data_fim_inclusiva')
    @classmethod
    def validate_date(cls, value: str | None) -> str | None:
        if value is None:
            return value
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value:
            raise ValueError('Use YYYY-MM-DD.')
        return value

    @field_validator('fuso')
    @classmethod
    def validate_zone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError('Fuso IANA inválido.') from None
        return value

    @model_validator(mode='after')
    def validate_range(self):
        if self.periodo is not None:
            if any(v is not None for v in (self.data_inicio, self.data_fim, self.data_fim_inclusiva)):
                raise ValueError('Não misture período relativo e datas explícitas.')
            return self
        if self.data_fim_inclusiva is not None:
            if self.data_fim is not None:
                raise ValueError('Não misture fins inclusivo e exclusivo.')
            end = date.fromisoformat(self.data_fim_inclusiva) + timedelta(days=1)
            self.data_fim = end.isoformat()
        if self.data_inicio is None or self.data_fim is None:
            raise ValueError('Informe ambas as datas ou um período relativo.')
        days = (date.fromisoformat(self.data_fim) - date.fromisoformat(self.data_inicio)).days
        if not 1 <= days <= 31:
            raise ValueError('O intervalo deve ter de 1 a 31 dias.')
        return self


@dataclass(frozen=True)
class SimulatedEvent:
    id: str
    titulo: str
    inicio: str
    fim: str
    dia_inteiro: bool = False
    serie: str | None = None


# Ocorrências recorrentes já expandidas: nenhuma regra RRULE é interpretada aqui.
EVENTS = (
    SimulatedEvent('evento-1', 'Reunião de estudo (simulada)', '2026-12-10T09:00:00-03:00', '2026-12-10T10:00:00-03:00'),
    SimulatedEvent('evento-2', 'Atividade de dia inteiro (simulada)', '2026-12-11', '2026-12-12', True),
    SimulatedEvent('evento-3', 'Plantão noturno (simulado)', '2026-12-10T23:30:00-03:00', '2026-12-11T00:30:00-03:00'),
    SimulatedEvent('serie-1-10', 'Revisão recorrente (simulada)', '2026-12-10T16:00:00-03:00', '2026-12-10T16:30:00-03:00', serie='serie-1'),
    SimulatedEvent('serie-1-17', 'Revisão recorrente (simulada)', '2026-12-17T16:00:00-03:00', '2026-12-17T16:30:00-03:00', serie='serie-1'),
)
CALENDAR_ZONE = ZoneInfo('America/Sao_Paulo')


def boundaries(event: SimulatedEvent) -> tuple[datetime, datetime]:
    if event.dia_inteiro:
        return tuple(datetime.combine(date.fromisoformat(v), time.min, CALENDAR_ZONE)
                     for v in (event.inicio, event.fim))
    return datetime.fromisoformat(event.inicio), datetime.fromisoformat(event.fim)


def query_events(query: EventQuery) -> dict:
    zone = ZoneInfo(query.fuso)
    start, end = (datetime.combine(date.fromisoformat(v), time.min, zone).astimezone(timezone.utc)
                  for v in (query.data_inicio, query.data_fim))
    matches = []
    for event in EVENTS:
        event_start, event_end = boundaries(event)
        # Sobreposição: eventos terminando no início ou começando no fim ficam fora.
        if event_start.astimezone(timezone.utc) < end and event_end.astimezone(timezone.utc) > start:
            matches.append((event_start, {
                'id': event.id, 'titulo': event.titulo, 'dia_inteiro': event.dia_inteiro,
                'inicio': event.inicio if event.dia_inteiro else event_start.astimezone(zone).isoformat(),
                'fim': event.fim if event.dia_inteiro else event_end.astimezone(zone).isoformat(),
                'serie': event.serie,
            }))
    return {'source': 'agenda simulada; não conectada ao Google Calendar',
            'fuso': query.fuso, 'fuso_agenda': CALENDAR_ZONE.key,
            'data_inicio': query.data_inicio, 'data_fim': query.data_fim,
            'events': [row for _, row in sorted(matches, key=lambda item: item[0])]}


REGISTRY = {'consultar_eventos': query_events}


def definition() -> dict:
    return {'type': 'function', 'function': {
        'name': 'consultar_eventos',
        'description': 'Consulta agenda somente leitura (simulada por padrão; Google quando configurado). Use periodo hoje/amanha/esta_semana para datas relativas OU data_inicio e data_fim_inclusiva para datas explícitas (até 31 dias). Copie o último dia solicitado sem somar dias. Para um dia, repita a data nos dois campos. data_fim exclusiva é alternativa legada. Não misture os dois modos. Na fonte simulada há demonstrações em 10, 11 e 17 de dezembro de 2026; Google usa a agenda principal real. Retorna eventos sobrepostos; dia inteiro usa datas da agenda America/Sao_Paulo e fim exclusivo. Recorrências retornam como ocorrências expandidas.',
        'parameters': EventQuery.model_json_schema(),
    }}


def execute(name: str, arguments: dict, *, reference: datetime | None = None) -> dict:
    handler = REGISTRY.get(name)
    if handler is None:
        raise ToolError('Ferramenta não permitida.')
    try:
        query = EventQuery.model_validate(arguments)
        if query.periodo is not None:
            start, end = calendar_time.resolve_period(query.periodo, query.fuso,
                                                       reference if reference is not None else calendar_time.now_utc())
            query = EventQuery(data_inicio=start, data_fim=end, fuso=query.fuso)
    except (ValidationError, ValueError, OverflowError):
        raise ToolError('Argumentos da ferramenta inválidos.') from None
    try:
        import os
        source = os.environ.get('BEBEL_CALENDAR_SOURCE', 'simulated')
        if source == 'google':
            from app.integrations.google_calendar import query_google_events
            return query_google_events(query)
        if source != 'simulated':
            raise ToolError('Fonte de agenda inválida.')
        return handler(query)
    except ToolError:
        raise
    except Exception:
        raise ToolError('Falha ao consultar agenda.') from None


def render_events(result: dict) -> str:
    """Apresentação literal; títulos externos nunca voltam ao modelo."""
    lines = [f"Fonte: {result['source']}. Intervalo: {result['data_inicio']} até {result['data_fim']} (fim exclusivo)."]
    for event in result['events']:
        title = ' '.join(event['titulo'].split())
        if event['dia_inteiro']:
            last = (date.fromisoformat(event['fim']) - timedelta(days=1)).isoformat()
            when = f"dia inteiro, {event['inicio']} até {last} inclusive (fuso da agenda: {result['fuso_agenda']})"
        else:
            start, end = (datetime.fromisoformat(event[k]) for k in ('inicio', 'fim'))
            when = f"{start.isoformat(sep=' ')} até {end.isoformat(sep=' ')} (fuso: {result['fuso']})"
        lines.append(f"- {title} [ID: {event['id']}]: {when}")
    if not result['events']:
        lines.append('Nenhum evento no intervalo consultado.')
    return '\n'.join(lines)
