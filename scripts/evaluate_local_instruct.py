"""Avaliação manual com dados fictícios; não conecta a API da Bebel."""
import json
import time
from pathlib import Path
from test_local_model import api, CASES

MODEL = 'qwen3:4b-instruct-2507-q4_K_M'


def main():
    show = api('/api/show', {'model': MODEL})
    report = {'model': MODEL, 'version': api('/api/version'),
              'identity': {k: v for k, v in show['model_info'].items() if k.startswith('general.')},
              'thinking': show.get('thinking'), 'template': show['template'], 'cases': []}
    if show['model_info'].get('general.finetune') != 'Instruct':
        raise RuntimeError('Variante inesperada; avaliação cancelada.')
    try:
        for name, prompt in CASES:
            # Tornar a conjunção explícita, preservando o conjunto de dados.
            if name == 'filtro_de_tarefas':
                prompt += ' Inclua uma tarefa somente se categoria for exatamente acadêmica E status for exatamente pendente; as duas condições devem ser satisfeitas simultaneamente.'
            started = time.monotonic()
            result = api('/api/chat', {
                'model': MODEL, 'stream': False, 'think': False, 'keep_alive': '5m',
                'messages': [
                    {'role': 'system', 'content': 'Você é Bebel. Responda em português. Você não tem ferramentas, contas externas ou capacidade de executar ações; não afirme ter executado uma ação.'},
                    {'role': 'user', 'content': prompt}],
                'options': {'num_ctx': 4096, 'num_predict': 256, 'temperature': 0.2, 'seed': 42}})
            row = {'name': name, 'prompt': prompt, 'answer': result.get('message', {}).get('content', ''),
                   'has_thinking': bool(result.get('message', {}).get('thinking')),
                   'done_reason': result.get('done_reason'), 'done': result.get('done'),
                   'seconds': round(time.monotonic() - started, 3),
                   'output_tokens': result.get('eval_count'), 'load_seconds': result.get('load_duration', 0) / 1e9}
            if name == 'filtro_de_tarefas':
                try:
                    row['correct_filter'] = json.loads(row['answer']) == {'ids': [1]}
                except ValueError:
                    row['correct_filter'] = False
            report['cases'].append(row)
            print(json.dumps(row, ensure_ascii=False), flush=True)
    finally:
        api('/api/generate', {'model': MODEL, 'keep_alive': 0})
        path = Path(__file__).resolve().parents[1] / 'reports/ollama-qwen3-instruct-explicit.json'
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    if any(r.get('correct_filter') is False or r['done_reason'] != 'stop' or not r['answer'].strip() or r['has_thinking'] for r in report['cases']):
        raise RuntimeError('Avaliação parcial; consultar relatório.')


if __name__ == '__main__':
    main()
