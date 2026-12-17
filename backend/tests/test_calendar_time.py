"""Datas relativas determinísticas, relógio único e fuso de referência."""
from datetime import datetime, timezone

import pytest
from app import calendar_time
from app.tools import events, registry, tasks
from test_ai import send_message
from test_event_tools import calendar  # noqa: F401
from test_ollama import local  # noqa: F401

REFERENCE = datetime(2026, 12, 10, 15, tzinfo=timezone.utc)


@pytest.mark.parametrize('period,start,end', [
    ('hoje', '2026-12-10', '2026-12-11'),
    ('amanha', '2026-12-11', '2026-12-12'),
    ('esta_semana', '2026-12-07', '2026-12-14'),
])
def test_period_resolution(period, start, end):
    result = registry.execute('consultar_eventos', {'periodo': period}, reference=REFERENCE)
    assert (result['data_inicio'], result['data_fim']) == (start, end)
    assert result['fuso'] == 'America/Sao_Paulo'


def test_reference_near_midnight_changes_local_date():
    reference = datetime(2027, 1, 1, 1, tzinfo=timezone.utc)
    assert calendar_time.resolve_period('hoje', 'America/Sao_Paulo', reference) == ('2026-12-31', '2027-01-01')
    assert calendar_time.resolve_period('hoje', 'UTC', reference) == ('2027-01-01', '2027-01-02')
    assert calendar_time.resolve_period('amanha', 'America/Sao_Paulo', reference) == ('2027-01-01', '2027-01-02')


@pytest.mark.parametrize('instant,start,end', [
    ('2026-12-13T15:00:00+00:00', '2026-12-07', '2026-12-14'),
    ('2026-12-14T15:00:00+00:00', '2026-12-14', '2026-12-21'),
    ('2027-01-01T15:00:00+00:00', '2026-12-28', '2027-01-04'),
])
def test_week_boundaries(instant, start, end):
    assert calendar_time.resolve_period('esta_semana', 'America/Sao_Paulo', datetime.fromisoformat(instant)) == (start, end)


def test_leap_year_and_dst():
    assert calendar_time.resolve_period('amanha', 'UTC', datetime(2028, 2, 28, tzinfo=timezone.utc)) == ('2028-02-29', '2028-03-01')
    assert calendar_time.resolve_period('amanha', 'America/New_York', datetime(2026, 3, 7, 17, tzinfo=timezone.utc)) == ('2026-03-08', '2026-03-09')


@pytest.mark.parametrize('args', [
    {'periodo': 'semana que vem'}, {'periodo': True}, {'periodo': None},
    {'periodo': 'hoje', 'data_inicio': '2026-12-10'},
    {'periodo': 'hoje', 'data_inicio': '2026-12-10', 'data_fim': '2026-12-11'},
    {'periodo': 'hoje', 'fuso': 'invalido'},
    {'periodo': 'hoje', 'reference': '2000-01-01'},
])
def test_invalid_period_or_conflicting_dates_never_execute(args, monkeypatch):
    def blocked(query):
        pytest.fail('Argumentos inválidos chegaram ao handler')
    monkeypatch.setitem(events.REGISTRY, 'consultar_eventos', blocked)
    with pytest.raises(tasks.ToolError):
        registry.execute('consultar_eventos', args, reference=REFERENCE)


def test_explicit_dates_ignore_reference():
    args = {'data_inicio': '2026-12-11', 'data_fim': '2026-12-12'}
    assert registry.execute('consultar_eventos', args, reference=REFERENCE) == registry.execute(
        'consultar_eventos', args, reference=datetime(2030, 1, 1, tzinfo=timezone.utc))


def test_naive_clock_rejected():
    with pytest.raises(ValueError):
        calendar_time.resolve_period('hoje', 'UTC', datetime(2026, 12, 10))


def test_request_uses_one_clock_snapshot_for_context_and_tool(calendar, monkeypatch):
    count = []
    def clock():
        count.append(1)
        return REFERENCE
    monkeypatch.setattr(calendar_time, 'now_utc', clock)
    calendar['responses'][0]['message']['tool_calls'][0]['function']['arguments'] = {'periodo': 'amanha'}
    response = send_message({'message': 'Consulte amanhã'})
    assert response.status_code == 200
    assert len(count) == 1
    system = calendar['calls'][0]['messages'][0]['content']
    assert '2026-12-10' in system and 'America/Sao_Paulo' in system
    assert len(calendar['calls']) == 1
    assert '2026-12-11 até 2026-12-12 (fim exclusivo)' in response.json()['reply']
