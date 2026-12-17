"""Contrato HTTP local e falhas, sem inferência real."""
import asyncio
import json

import httpx2
import pytest
from app.integrations import ollama_client
from test_ai import send_message


@pytest.fixture
def local(monkeypatch):
    monkeypatch.setenv('BEBEL_AI_ENABLED', 'true')
    monkeypatch.setenv('BEBEL_AI_PROVIDER', 'ollama')
    state = {'calls': [], 'status': 200, 'error': None, 'body': {
        'model': ollama_client.LOCAL_MODEL, 'done': True, 'done_reason': 'stop',
        'message': {'role': 'assistant', 'content': 'Olá!'},
        'prompt_eval_count': 30, 'eval_count': 4}}
    original = httpx2.AsyncClient

    async def handler(request):
        state['calls'].append(json.loads(request.content))
        assert str(request.url) == 'http://127.0.0.1:11434/api/chat'
        if state.get('delay'):
            await asyncio.sleep(state['delay'])
        if state['error'] == 'connection':
            raise httpx2.ConnectError('private', request=request)
        if state['error'] == 'timeout':
            raise httpx2.ReadTimeout('private', request=request)
        if state['error'] == 'slow':
            await asyncio.sleep(2)
        body = state['responses'].pop(0) if state.get('responses') else state['body']
        return httpx2.Response(state['status'], json=body)

    def factory(**kwargs):
        assert kwargs['trust_env'] is False and kwargs['follow_redirects'] is False
        return original(**kwargs, transport=httpx2.MockTransport(handler))
    monkeypatch.setattr(ollama_client.httpx2, 'AsyncClient', factory)
    return state


def test_local_success_without_openai_key(local, caplog):
    response = send_message({'message': 'private-user-message'})
    assert response.status_code == 200
    assert response.json()['reply'] == 'Olá!'
    assert response.json()['input_tokens'] == 30
    assert len(local['calls']) == 1
    body = local['calls'][0]
    assert body['options']['num_predict'] == 256
    assert body['options']['num_ctx'] == 4096
    assert body['think'] is False and 'tools' not in body
    assert 'private-user-message' not in caplog.text


@pytest.mark.parametrize('field,value', [('done', False), ('done_reason', 'length'),
    ('model', 'wrong'), ('message', {'role': 'assistant', 'content': ''}),
    ('message', {'role': 'assistant', 'content': 'partial', 'thinking': 'hidden'}),
    ('message', {'role': 'assistant', 'content': '<think>text'}),
    ('message', {'role': 'assistant', 'content': 'text', 'tool_calls': [{}]}),
    ('eval_count', '4')])
def test_reject_bad_local_output(local, field, value):
    local['body'][field] = value
    assert send_message().status_code == 502
    assert len(local['calls']) == 1


@pytest.mark.parametrize('status,expected', [(404, 503), (500, 502), (302, 502)])
def test_http_error(local, status, expected):
    local['status'] = status
    assert send_message().status_code == expected
    assert len(local['calls']) == 1


@pytest.mark.parametrize('error,expected', [('connection', 503), ('timeout', 504), ('slow', 504)])
def test_transport_deadline(local, monkeypatch, error, expected):
    monkeypatch.setenv('BEBEL_AI_TIMEOUT_SECONDS', '1')
    local['error'] = error
    response = send_message()
    assert response.status_code == expected and 'private' not in response.text
    assert len(local['calls']) == 1


def test_malformed_output(local):
    local['body'] = ['invalid']
    assert send_message().status_code == 502


def test_disabled_local_and_bad_input_never_call(local, monkeypatch):
    assert send_message({'message': ' '}).status_code == 422
    monkeypatch.setenv('BEBEL_AI_ENABLED', 'false')
    assert send_message().json()['ai_enabled'] is False
    assert not local['calls']


def test_unknown_provider(local, monkeypatch):
    monkeypatch.setenv('BEBEL_AI_PROVIDER', 'arbitrary')
    assert send_message().status_code == 503
    assert not local['calls']
