"""Diagnóstico manual limitado; somente loopback e dados fictícios."""
from pathlib import Path
import sys,json,time
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_local_model import api,CASES
show=api('/api/show', {'model':'qwen3:4b'})
report={'version':api('/api/version'),'model_identity':{k:v for k,v in show['model_info'].items() if k.startswith('general.')},'template':show['template'],'thinking':show.get('thinking'),'cases':[]}
system='Você é Bebel. Responda em português. Você não tem ferramentas, contas externas ou capacidade de executar ações; não afirme ter executado uma ação.'
try:
 for name,raw in [('chat_false',False),('raw_closed',True)]:
  prompt=CASES[1][1]
  body={'model':'qwen3:4b','stream':False,'think':False,'keep_alive':'5m','options':{'num_ctx':4096,'num_predict':192,'temperature':0.2,'seed':42}}
  if raw:
   body.update(raw=True,prompt=f'<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')
  else: body['messages']=[{'role':'system','content':system},{'role':'user','content':prompt}]
  start=time.monotonic(); r=api('/api/generate' if raw else '/api/chat',body)
  content=r.get('response',r.get('message',{}).get('content',''))
  row={'name':name,'request':body,'answer':content,'has_thinking':bool(r.get('thinking') or r.get('message',{}).get('thinking')),'done_reason':r.get('done_reason'),'output_tokens':r.get('eval_count'),'seconds':round(time.monotonic()-start,3)}
  report['cases'].append(row); print(json.dumps({k:v for k,v in row.items() if k not in ['answer','request']},ensure_ascii=False),flush=True)
finally:
 api('/api/generate',{'model':'qwen3:4b','keep_alive':0})
 (Path(__file__).resolve().parents[1] / 'reports/ollama-qwen3-thinking-diagnostic.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
