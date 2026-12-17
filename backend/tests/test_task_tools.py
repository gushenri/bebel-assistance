"""Política de ferramentas e fluxo completo com provedor simulado."""
import copy
import json
import logging

import pytest
from app.tools import tasks
from test_ai import send_message
from test_ollama import local  # noqa: F401 — fixture compartilhada


def call(name='listar_tarefas', arguments=None):
    return {'type': 'function', 'function': {'name': name, 'arguments': arguments if arguments is not None else {
        'categoria': 'acadêmica', 'status': 'pendente'}}}


def response_with_calls(local, calls):
    body = copy.deepcopy(local['body'])
    body['message'] = {'role': 'assistant', 'content': '', 'tool_calls': calls}
    return body


@pytest.fixture
def tools(local, monkeypatch):
    monkeypatch.setenv('BEBEL_TOOLS_ENABLED', 'true')
    return local


def test_filter_conjunction_empty_and_no_mutation():
    first = tasks.execute('listar_tarefas', {'categoria': 'acadêmica', 'status': 'pendente'})
    assert [t['id'] for t in first['tasks']] == [1]
    first['tasks'][0]['titulo'] = 'modified'
    assert tasks.execute('listar_tarefas', {})['tasks'][0]['titulo'] != 'modified'
    assert len(tasks.execute('listar_tarefas', {})['tasks']) == 3
    assert tasks.execute('listar_tarefas', {'categoria': 'profissional'})['tasks'] == []
    assert len(tasks.execute('listar_tarefas', {'categoria': None})['tasks']) == 3


@pytest.mark.parametrize('arguments', [{'categoria': 'outra'}, {'status': 1}, {'status': True},
    {'status': ['pendente']}, {'comando': 'delete'}, {'categoria': 'acadêmica', 'extra': None}])
def test_invalid_arguments_block_handler(arguments, monkeypatch):
    def blocked(filters):
        pytest.fail('Argumentos inválidos chegaram ao executor')
    monkeypatch.setitem(tasks.REGISTRY, 'listar_tarefas', blocked)
    with pytest.raises(tasks.ToolError, match='Argumentos'):
        tasks.execute('listar_tarefas', arguments)


def test_tool_cycle_receives_data_and_sums_usage(tools, caplog):
    caplog.set_level(logging.INFO)
    tools['responses'] = [response_with_calls(tools, [call()]), copy.deepcopy(tools['body'])]
    response = send_message({'message': 'private-message'})
    assert response.status_code == 200
    assert response.json()['input_tokens'] == 60
    assert response.json()['output_tokens'] == 8
    assert len(tools['calls']) == 2
    first, second = tools['calls']
    assert first['tools'][0]['function']['parameters']['additionalProperties'] is False
    assert 'tools' not in second
    assert second['messages'][-2]['tool_calls'] == [call()]
    result = json.loads(second['messages'][-1]['content'])
    assert [t['id'] for t in result['tasks']] == [1]
    assert second['messages'][-1]['tool_name'] == 'listar_tarefas'
    assert 'run_id=' in caplog.text and 'tool=listar_tarefas status=completed' in caplog.text
    assert 'private-message' not in caplog.text and 'Revisar capítulo' not in caplog.text


@pytest.mark.parametrize('calls', [[call('shell')], [call(arguments={'status': 'inválido'})],
    [call(), call()], [{'function': {'name': 'listar_tarefas', 'arguments': '{}'}}]])
def test_untrusted_calls_fail_before_execution(tools, monkeypatch, calls):
    def blocked(filters):
        pytest.fail('Pedido inválido executou a ferramenta')
    monkeypatch.setitem(tasks.REGISTRY, 'listar_tarefas', blocked)
    tools['body'] = response_with_calls(tools, calls)
    assert send_message().status_code == 502
    assert len(tools['calls']) == 1


def test_tool_failure_is_sanitized(tools, monkeypatch):
    def fail(filters):
        raise RuntimeError('private-secret')
    monkeypatch.setitem(tasks.REGISTRY, 'listar_tarefas', fail)
    tools['body'] = response_with_calls(tools, [call()])
    response = send_message()
    assert response.status_code == 502 and 'private-secret' not in response.text
    assert len(tools['calls']) == 1


def test_repeated_call_is_not_executed_twice(tools, monkeypatch):
    executions = []
    def track(filters):
        executions.append(filters)
        return {'tasks': []}
    monkeypatch.setitem(tasks.REGISTRY, 'listar_tarefas', track)
    tools['body'] = response_with_calls(tools, [call()])
    assert send_message().status_code == 502
    assert len(tools['calls']) == 2 and len(executions) == 1


def test_final_truncation_is_failure(tools):
    final = copy.deepcopy(tools['body'])
    final['done_reason'] = 'length'
    tools['responses'] = [response_with_calls(tools, [call()]), final]
    assert send_message().status_code == 502
    assert len(tools['calls']) == 2


def test_openai_tools_blocked(tools, monkeypatch):
    monkeypatch.setenv('BEBEL_AI_PROVIDER', 'openai')
    assert send_message().status_code == 503
    assert tools['calls'] == []


def test_deadline_is_shared_by_both_model_calls(tools, monkeypatch):
    monkeypatch.setenv('BEBEL_AI_TIMEOUT_SECONDS', '1')
    tools['delay'] = 0.6
    tools['responses'] = [response_with_calls(tools, [call()]), copy.deepcopy(tools['body'])]
    response = send_message()
    assert response.status_code == 504
    assert len(tools['calls']) == 2


def test_empty_result_is_returned_to_model(tools):
    tools['responses'] = [response_with_calls(tools, [call(arguments={'categoria': 'profissional'})]),
                          copy.deepcopy(tools['body'])]
    assert send_message().status_code == 200
    assert json.loads(tools['calls'][1]['messages'][-1]['content'])['tasks'] == []
