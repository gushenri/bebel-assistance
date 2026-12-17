"""Referência temporal da aplicação; nunca fornecida pelo texto do usuário."""
from datetime import datetime, timedelta, timezone
from typing import Literal
from zoneinfo import ZoneInfo

DEFAULT_ZONE = 'America/Sao_Paulo'
RelativePeriod = Literal['hoje', 'amanha', 'esta_semana']


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def resolve_period(period: RelativePeriod, zone: str, reference: datetime) -> tuple[str, str]:
    if reference.tzinfo is None or reference.utcoffset() is None:
        raise ValueError('Referência deve conter fuso.')
    today = reference.astimezone(ZoneInfo(zone)).date()
    if period == 'hoje':
        start, days = today, 1
    elif period == 'amanha':
        start, days = today + timedelta(days=1), 1
    elif period == 'esta_semana':
        start, days = today - timedelta(days=today.weekday()), 7
    else:
        raise ValueError('Período não suportado.')
    return start.isoformat(), (start + timedelta(days=days)).isoformat()


def model_context(reference: datetime) -> str:
    local = reference.astimezone(ZoneInfo(DEFAULT_ZONE))
    return (
        f'Referência temporal do servidor: {reference.isoformat()}; '
        f'data local: {local.date().isoformat()}; fuso padrão: {DEFAULT_ZONE}. '
        'Para hoje, amanhã ou esta semana, use consultar_eventos com periodo '
        'hoje, amanha ou esta_semana, respectivamente, omitindo data_inicio e data_fim. '
        'O código resolve as datas no fuso solicitado; não calcule datas relativas. '
        'Esta semana significa segunda-feira inclusiva até a próxima segunda exclusiva. '
        'Se houver datas explícitas, informe data_inicio e data_fim_inclusiva e omita periodo. '
        'Copie o último dia X em data_fim_inclusiva; o código calcula o dia seguinte. Para um dia único, repita a data nos dois campos. '
        'Na falta de fuso, use o padrão. Não substitua esta referência por datas fictícias dos eventos.'
    )
