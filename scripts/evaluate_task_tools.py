"""Avaliação manual da rota e das ferramentas com dados exclusivamente fictícios."""
import asyncio
import json
import logging
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from httpx import ASGITransport, AsyncClient
from app.main import app
from test_local_model import api


async def main():
    os.environ['BEBEL_AI_ENABLED'] = 'true'
    os.environ['BEBEL_AI_PROVIDER'] = 'ollama'
    os.environ['BEBEL_TOOLS_ENABLED'] = 'true'
    records = []
    class Capture(logging.Handler):
        def emit(self, record):
            records.append(record.getMessage())
    logger = logging.getLogger('app.integrations.ollama_client')
    handler = Capture()
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    report = {'model': 'qwen3:4b-instruct-2507-q4_K_M', 'cases': []}
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
            for prompt in ['Consulte as tarefas fictícias acadêmicas pendentes e liste seus IDs e títulos.',
                           'Consulte as tarefas fictícias profissionais pendentes.']:
                records.clear()
                start = time.monotonic()
                response = await client.post('/messages', json={'message': prompt})
                row = {'prompt': prompt, 'status': response.status_code, 'body': response.json(),
                       'seconds': round(time.monotonic() - start, 3), 'events': list(records)}
                report['cases'].append(row)
                print(json.dumps(row, ensure_ascii=False), flush=True)
    finally:
        logger.removeHandler(handler)
        api('/api/generate', {'model': report['model'], 'keep_alive': 0})
        report['loaded_models_after'] = len(api('/api/ps').get('models', []))
        path = Path(__file__).resolve().parents[1] / 'reports/ollama-task-tools.json'
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    if any(r['status'] != 200 or not any('tool=listar_tarefas status=completed' in e for e in r['events']) for r in report['cases']):
        raise RuntimeError('Avaliação parcial: consultar relatório; texto final exige inspeção manual.')


if __name__ == '__main__':
    asyncio.run(main())
