"""Avaliação local reproduzível: agenda fictícia, captura de argumentos apenas no relatório."""
import argparse
import asyncio
import json
import os
import sys
import time
from pathlib import Path
from unittest.mock import patch
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from httpx import ASGITransport, AsyncClient
from app.main import app
from app.tools import registry
from test_local_model import api

REFERENCE = datetime(2026, 12, 10, 15, tzinfo=timezone.utc)
CASES = [
    ('dia_explicito', 'Consulte os eventos simulados de 10 de dezembro de 2026 em America/Sao_Paulo. Liste IDs, títulos e horários de todos os eventos.', '2026-12-10', '2026-12-11', 'America/Sao_Paulo'),
    ('dia_inteiro', 'Quais os eventos simulados em 11 de dezembro de 2026 em America/Sao_Paulo? Liste IDs, títulos e horários ou dia inteiro.', '2026-12-11', '2026-12-12', 'America/Sao_Paulo'),
    ('vazio', 'Consulte a agenda simulada de 12 de dezembro de 2026 em America/Sao_Paulo.', '2026-12-12', '2026-12-13', 'America/Sao_Paulo'),
    ('fuso_utc', 'Consulte os eventos simulados de 11 de dezembro de 2026 no fuso UTC. Liste IDs e horários.', '2026-12-11', '2026-12-12', 'UTC'),
    ('periodo', 'Consulte a agenda simulada de 10 a 17 de dezembro de 2026, incluindo os dois dias, em America/Sao_Paulo. Liste os IDs.', '2026-12-10', '2026-12-18', 'America/Sao_Paulo'),
]
RELATIVE = [
    ('hoje', 'Quais os eventos simulados de hoje? Liste IDs e horários.', '2026-12-10', '2026-12-11', 'America/Sao_Paulo'),
    ('amanha', 'Quais os eventos simulados de amanhã? Liste IDs e horários ou dia inteiro.', '2026-12-11', '2026-12-12', 'America/Sao_Paulo'),
    ('semana', 'Consulte os eventos simulados desta semana. Liste os IDs.', '2026-12-07', '2026-12-14', 'America/Sao_Paulo'),
]


async def main(mode):
    os.environ.update(BEBEL_AI_ENABLED='true', BEBEL_AI_PROVIDER='ollama', BEBEL_TOOLS_ENABLED='true', BEBEL_CALENDAR_SOURCE='simulated')
    report = {'reference_utc': REFERENCE.isoformat() if mode == 'relative' else None,
              'mode': mode, 'model': 'qwen3:4b-instruct-2507-q4_K_M', 'cases': []}
    original = registry.execute
    captured = []
    def capture(name, arguments, **kwargs):
        result = original(name, arguments, **kwargs)
        captured.append({'name': name, 'arguments': arguments, 'result': result})
        return result
    try:
        with patch.object(registry, 'execute', capture):
            async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
                for name, prompt, start, end, zone in CASES + (RELATIVE if mode == 'relative' else []):
                    captured.clear()
                    started = time.monotonic()
                    response = await client.post('/messages', json={'message': prompt})
                    valid = (response.status_code == 200 and len(captured) == 1
                             and captured[0]['name'] == 'consultar_eventos'
                             and all(captured[0]['result'].get(k) == v for k, v in
                                     [('data_inicio', start), ('data_fim', end), ('fuso', zone)]))
                    row = {'name': name, 'prompt': prompt, 'expected_interval': [start, end, zone],
                           'status': response.status_code, 'seconds': round(time.monotonic()-started, 3),
                           'body': response.json(), 'tool_calls': list(captured), 'correct_tool_and_interval': valid,
                           'relative_mode_used': (captured[0]['arguments'].get('periodo') == {'hoje': 'hoje', 'amanha': 'amanha', 'semana': 'esta_semana'}.get(name)) if name in {'hoje', 'amanha', 'semana'} and captured else None,
                           'text_review': 'pending_manual_review'}
                    report['cases'].append(row)
                    print(json.dumps({'name': name, 'status': response.status_code, 'correct_tool_and_interval': valid}, ensure_ascii=False), flush=True)
    finally:
        path = Path(__file__).resolve().parents[1] / f'reports/calendar-{mode}-deterministic.json'
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
        api('/api/generate', {'model': report['model'], 'keep_alive': 0})
    if not all(r['correct_tool_and_interval'] and r.get('relative_mode_used') is not False for r in report['cases']):
        raise RuntimeError('Avaliação parcial; resultados preservados. Texto final requer inspeção manual.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['baseline', 'relative'], default='baseline')
    args = parser.parse_args()
    if args.mode == 'relative':
        from app import calendar_time
        with patch.object(calendar_time, 'now_utc', return_value=REFERENCE):
            asyncio.run(main(args.mode))
    else:
        asyncio.run(main(args.mode))
