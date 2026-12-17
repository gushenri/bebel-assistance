"""Datas, fusos, autorização e integração HTTP sem Google ou modelo real."""
import copy
import json
import logging

import pytest
from app.tools import events, registry, tasks
from test_ai import send_message
from test_ollama import local  # noqa: F401 — fixture compartilhada


ARGS = {'data_inicio': '2026-12-10', 'data_fim': '2026-12-11'}


def query(**changes):
    return registry.execute('consultar_eventos', ARGS | changes)


def test_day_query_sorted_and_new_results():
    result = query()
    assert [r['id'] for r in result['events']] == ['evento-1', 'serie-1-10', 'evento-3']
    assert 'simulada' in result['source']
    assert result['fuso'] == 'America/Sao_Paulo'
    result['events'][0]['titulo'] = 'alterado'
    assert query()['events'][0]['titulo'] != 'alterado'


def test_overnight_and_all_day_exclusive_end():
    result = query(data_inicio='2026-12-11', data_fim='2026-12-12')
    assert [r['id'] for r in result['events']] == ['evento-3', 'evento-2']
    all_day = result['events'][1]
    assert all_day['dia_inteiro'] is True
    assert all_day['inicio'] == '2026-12-11' and all_day['fim'] == '2026-12-12'
    assert query(data_inicio='2026-12-12', data_fim='2026-12-13')['events'] == []


def test_timezone_changes_day_membership():
    result = query(data_inicio='2026-12-11', data_fim='2026-12-12', fuso='UTC')
    assert [r['id'] for r in result['events']] == ['evento-3', 'evento-2']
    assert result['events'][0]['inicio'] == '2026-12-11T02:30:00+00:00'
    assert 'evento-3' not in [r['id'] for r in query(fuso='UTC')['events']]


def test_expanded_recurring_occurrences():
    result = query(data_fim='2026-12-18')
    occurrences = [r for r in result['events'] if r['serie'] == 'serie-1']
    assert [r['id'] for r in occurrences] == ['serie-1-10', 'serie-1-17']


def test_exact_overlap_boundaries(monkeypatch):
    monkeypatch.setattr(events, 'EVENTS', (
        events.SimulatedEvent('before', 'Antes', '2026-12-09T23:00:00-03:00', '2026-12-10T00:00:00-03:00'),
        events.SimulatedEvent('inside', 'Dentro', '2026-12-10T00:00:00-03:00', '2026-12-11T00:00:00-03:00'),
        events.SimulatedEvent('after', 'Depois', '2026-12-11T00:00:00-03:00', '2026-12-11T01:00:00-03:00'),
    ))
    assert [r['id'] for r in query()['events']] == ['inside']


def test_dst_transition_uses_local_day_not_fixed_24_hours(monkeypatch):
    monkeypatch.setattr(events, 'EVENTS', (
        events.SimulatedEvent('inside', 'Fim do dia', '2026-03-09T03:30:00+00:00', '2026-03-09T03:45:00+00:00'),
        events.SimulatedEvent('after', 'Dia seguinte', '2026-03-09T04:00:00+00:00', '2026-03-09T04:30:00+00:00'),
    ))
    result = query(data_inicio='2026-03-08', data_fim='2026-03-09', fuso='America/New_York')
    assert [r['id'] for r in result['events']] == ['inside']
    assert result['events'][0]['inicio'] == '2026-03-08T23:30:00-04:00'


@pytest.mark.parametrize('args', [
    {}, {'data_inicio': '2026-12-10'}, ARGS | {'data_inicio': '10/12/2026'},
    ARGS | {'data_inicio': '2026-02-30'}, ARGS | {'data_inicio': '20261210'},
    ARGS | {'data_fim': '2026-12-10'}, ARGS | {'data_fim': '2026-12-09'},
    ARGS | {'data_fim': '2027-01-11'}, ARGS | {'data_fim': None},
    ARGS | {'data_inicio': 20261210}, ARGS | {'fuso': 'Inventado/Fuso'},
    ARGS | {'fuso': '/etc/passwd'}, ARGS | {'fuso': True},
    ARGS | {'comando': 'apagar'}, ARGS | {'calendar_id': 'conta-real'},
])
def test_bad_arguments_never_reach_handler(monkeypatch, args):
    def blocked(filters):
        pytest.fail('Argumentos inválidos chegaram ao handler')
    monkeypatch.setitem(events.REGISTRY, 'consultar_eventos', blocked)
    with pytest.raises(tasks.ToolError, match='Argumentos'):
        registry.execute('consultar_eventos', args)


def test_range_limit_31_days():
    assert query(data_fim='2027-01-10')['data_fim'] == '2027-01-10'


def test_unknown_tool():
    with pytest.raises(tasks.ToolError, match='permitida'):
        registry.execute('apagar_evento', ARGS)


@pytest.fixture
def calendar(local, monkeypatch):
    monkeypatch.setenv('BEBEL_TOOLS_ENABLED', 'true')
    first = copy.deepcopy(local['body'])
    first['message'] = {'role': 'assistant', 'content': '', 'tool_calls': [{
        'type': 'function', 'function': {'name': 'consultar_eventos', 'arguments': dict(ARGS)}}]}
    final = copy.deepcopy(local['body'])
    final['message']['content'] = 'Eventos da agenda simulada.'
    local['responses'] = [first, final]
    return local


def test_calendar_tool_cycle_and_sanitized_logs(calendar, caplog):
    caplog.set_level(logging.INFO)
    response = send_message({'message': 'private-calendar-question'})
    assert response.status_code == 200 and len(calendar['calls']) == 1
    definitions = calendar['calls'][0]['tools']
    assert {d['function']['name'] for d in definitions} == {'listar_tarefas', 'consultar_eventos'}
    schema = definitions[1]['function']['parameters']
    assert schema['additionalProperties'] is False
    assert {'data_inicio', 'data_fim', 'periodo', 'fuso'} <= schema['properties'].keys()
    text = response.json()['reply']
    assert 'evento-1' in text and 'serie-1-10' in text and 'evento-3' in text
    assert '2026-12-10 23:30:00-03:00 até 2026-12-11 00:30:00-03:00' in text
    assert 'tool=consultar_eventos status=completed' in caplog.text
    assert 'private-calendar-question' not in caplog.text and 'Reunião de estudo' not in caplog.text


def test_calendar_failure_does_not_produce_success(calendar, monkeypatch):
    def fail(query):
        raise RuntimeError('private-credential')
    monkeypatch.setitem(events.REGISTRY, 'consultar_eventos', fail)
    response = send_message()
    assert response.status_code == 502 and 'private-credential' not in response.text
    assert len(calendar['calls']) == 1


def test_bad_range_aborts_cycle(calendar, monkeypatch):
    calendar['responses'][0]['message']['tool_calls'][0]['function']['arguments']['data_fim'] = '2026-12-09'
    response = send_message()
    assert response.status_code == 502 and len(calendar['calls']) == 1


def test_calendar_tool_disabled(calendar, monkeypatch):
    monkeypatch.setenv('BEBEL_TOOLS_ENABLED', 'false')
    assert send_message().status_code == 502
    assert len(calendar['calls']) == 1 and 'tools' not in calendar['calls'][0]


def test_inclusive_end_resolved_in_code():
    result = registry.execute('consultar_eventos', {'data_inicio': '2026-12-10', 'data_fim_inclusiva': '2026-12-17'})
    assert result['data_fim'] == '2026-12-18'
    assert 'serie-1-17' in [e['id'] for e in result['events']]


@pytest.mark.parametrize('args', [
    ARGS | {'data_fim_inclusiva': '2026-12-17'},
    {'periodo': 'hoje', 'data_fim_inclusiva': '2026-12-17'},
    {'data_inicio': '2026-12-10', 'data_fim_inclusiva': '2026-12-09'},
    {'data_inicio': '2026-12-10', 'data_fim_inclusiva': '2027-01-10'},
    {'data_inicio': '9999-12-31', 'data_fim_inclusiva': '9999-12-31'},
])
def test_invalid_inclusive_ranges(args):
    with pytest.raises(tasks.ToolError):
        registry.execute('consultar_eventos', args)


def test_all_day_and_utc_literal_rendering():
    result = query(data_inicio='2026-12-11', data_fim='2026-12-12', fuso='UTC')
    text = events.render_events(result)
    assert '2026-12-11 02:30:00+00:00 até 2026-12-11 03:30:00+00:00' in text
    assert 'dia inteiro, 2026-12-11 até 2026-12-11 inclusive (fuso da agenda: America/Sao_Paulo)' in text
