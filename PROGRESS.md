# Progresso

Atualizado em 09/12/2026, horário de referência America/Sao_Paulo.

## Estado atual

- Modo: implementação direta com explicações antes e durante cada etapa; sem exercícios obrigatórios.
- Fases 0 e 1: documentação, ambiente Python 3.13 e Git preparados.
- Fase 2 em andamento: API FastAPI criada em `backend/app/main.py` com `GET /health` e resposta `{"status":"ok"}`.
- Contrato de resposta tipado com Pydantic; documentação em `/docs` e contrato em `/openapi.json`.
- Adicionados teste de contrato HTTP, configuração de pacote editável e dependências diretas em pyproject.toml.
- Versões diretas/transitivas registradas em requirements-dev.lock para o ambiente validado.
- Execução usa `--app-dir backend`; pytest usa `pythonpath` explícito para evitar dependência da descoberta do pacote editável neste ambiente.
- Git local na branch `main`; sem remoto.
- Nenhuma IA, banco, credencial ou integração externa configurados.
- Servidor iniciado apenas para verificação e encerrado ao final; nenhum servidor deixado rodando.

## Próximo passo

Ainda na fase 2, criar entrada de mensagem com contrato e validação, incluindo casos inválidos e erros. Não simular uma resposta de IA como se fosse real. Integração com o modelo começa na fase 3.

## Decisões pendentes

- Selecionar modelo, orçamento e política de dados antes de chamadas pagas e dados reais.
- Configurar remoto GitHub quando solicitado.

## Verificações do incremento

- pytest: um teste passou, sem avisos, verificando status 200, tipo de conteúdo e JSON de `/health`.
- pip check: nenhuma dependência quebrada.
- Servidor Uvicorn real em loopback e porta temporária: `/health` e `/openapi.json` verificados; processo encerrado ao final.
- README com comandos de instalação, execução e teste; explicações e decisões atualizadas.
