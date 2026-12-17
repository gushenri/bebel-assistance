<div align="center">
  <img src="img_marca/bebel-simbolo-rosa.svg" alt="Símbolo da Bebel: laço com pata" width="92">
  <h1>bebel.</h1>
  <p><strong>Inteligência com alma. Seu universo pessoal.</strong></p>
  <p>Uma assistente pessoal em construção, com presença visual, IA local e ferramentas com limites explícitos.</p>
  <p><a href="#começar">Começar</a> · <a href="#o-que-já-funciona">Funcionalidades</a> · <a href="#segurança-e-privacidade">Segurança</a> · <a href="#documentação">Documentação</a></p>
</div>

![Bebel no desktop: mascote central, ambiente cósmico, conversa e controles](docs/images/bebel-desktop.jpg)

> **Projeto pessoal e experimental.** Execução local; IA desligada por padrão. Publicar o código no GitHub não disponibiliza a API na internet.

## Uma companhia com identidade

A Bebel combina uma experiência visual inspirada na sua mascote com uma aplicação de verdade: interface em TypeScript, API em Python e chamadas de ferramentas validadas pelo código. O objetivo é construir uma assistente útil aos poucos, com explicações, testes e segurança desde o início.

## O que já funciona

| Recurso | Estado atual |
| --- | --- |
| Companion Experience | Interface responsiva, mascote reativa, partículas, iluminação, modos Companion/Foco/Ambiente e pausa |
| Conversa por texto | Interface conectada à API local, com estados de envio, interrupção, offline e falha |
| IA local | Ollama + Qwen3 4B Instruct, habilitado explicitamente, sem fallback para nuvem |
| Tarefas | Consulta de dados **fictícios**, com filtros validados; sem banco de tarefas pessoal |
| Agenda | Dados simulados por padrão; integração opcional Google Calendar **somente leitura** |
| OpenAI | Adaptador implementado e testado por simulação; exige chave/modelo e ativação explícita |

**Ainda não implementados:** memória entre mensagens, histórico persistente, envio de e-mail, edição de eventos, voz, anexos e automações. Alguns controles e painéis representam funcionalidades futuras; sua presença na interface não significa integração concluída.

<details>
<summary><strong>Ver a experiência no celular</strong></summary>
<br>
<p align="center"><img src="docs/images/bebel-mobile.jpg" alt="Interface móvel da Bebel com mascote, modos e campo de conversa" width="300"></p>
</details>

## Começar

Pré-requisitos: **Python 3.13**, **Node.js com npm** e Git. O frontend foi validado com Node.js 24. Dependências Python fixadas em `requirements-dev.lock`; dependências do frontend em `frontend/package-lock.json`.

Clone este repositório pelo botão **Code** do GitHub e entre na pasta clonada. Na raiz:

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.lock
python -m pip install --no-build-isolation --no-deps -e .
python -m pip check
```

**Terminal 1 — API:**

```sh
.venv/bin/python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

**Terminal 2 — interface:**

```sh
cd frontend
npm ci
npm run dev
```

Abra **http://127.0.0.1:5173**. A interface encaminha `/api` para a API na porta 8000 usando o proxy do Vite. Com IA desligada, o envio apenas confirma o recebimento; não produz uma resposta de modelo nem executa uma tarefa.

- Saúde da API: http://127.0.0.1:8000/health
- Documentação interativa: http://127.0.0.1:8000/docs
- Para encerrar os servidores: `Ctrl+C` em cada terminal.

O Vite precisa de uma porta livre: `strictPort` impede trocar silenciosamente a porta. A documentação `/docs` pode precisar de internet para recursos de CDN.

## Ativar IA local

Com Ollama instalado, inicie o serviço restrito à máquina:

```sh
OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1 OLLAMA_CONTEXT_LENGTH=4096 OLLAMA_NUM_PARALLEL=1 ollama serve
```

Em outro terminal, baixe o modelo avaliado (aproximadamente 2,5 GB):

```sh
ollama pull qwen3:4b-instruct-2507-q4_K_M
```

Reinicie a API na raiz com ativação explícita:

```sh
BEBEL_AI_ENABLED=true BEBEL_AI_PROVIDER=ollama BEBEL_TOOLS_ENABLED=true \
  .venv/bin/python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Experimente: “Consulte as tarefas fictícias acadêmicas pendentes”. A agenda simulada usa eventos fixos em 10, 11 e 17 de dezembro de 2026; outros períodos podem retornar lista vazia. Cada mensagem é independente, mesmo que a interface mostre a conversa da sessão.

**Limites:** contexto local de 4.096 tokens; até uma ferramenta e duas inferências por mensagem; saída de 256 tokens por chamada e prazo global de 20 segundos por padrão. A resposta da agenda é formatada pelo Python, sem segunda inferência. O modelo ainda pode escolher ferramenta ou intervalo incorretamente: confira o resultado. Não há retentativas automáticas. Timeout da API não garante interrupção imediata do processamento no provedor.

Para liberar a memória do modelo: `ollama stop qwen3:4b-instruct-2507-q4_K_M`.

## Configuração

A aplicação lê o ambiente do processo. **Não carrega `.env` automaticamente**; `.env.example` é apenas referência sem segredos. Reinicie a API após mudar variáveis.

| Variável | Padrão | Uso |
| --- | --- | --- |
| `BEBEL_AI_ENABLED` | `false` | Habilita chamadas ao provedor |
| `BEBEL_AI_PROVIDER` | `openai` | `ollama` ou `openai` |
| `BEBEL_TOOLS_ENABLED` | `false` | Ferramentas registradas, disponíveis apenas com Ollama |
| `BEBEL_CALENDAR_SOURCE` | `simulated` | `google` exige OAuth local |
| `BEBEL_MAX_OUTPUT_TOKENS` | `256` | Entre 16 e 1.024, por chamada |
| `BEBEL_AI_TIMEOUT_SECONDS` | `20` | Entre 1 e 60 segundos |
| `OPENAI_API_KEY` | ausente | Credencial privada, apenas no backend |
| `OPENAI_MODEL` | vazio | Modelo escolhido explicitamente para OpenAI |

OpenAI usa a Responses API com `store=false`, sem fallback automático. Ativá-la envia mensagens ao provedor e pode gerar custos. Não existe teto financeiro acumulado na aplicação; defina orçamento e controles no provedor antes de ativar. `store=false` não elimina todas as políticas de retenção externas.

<details>
<summary><strong>Conectar Google Calendar — opcional e somente leitura</strong></summary>

O padrão continua simulado. Para sua própria conta, habilite Calendar API no Google Cloud, configure o consentimento e crie um cliente OAuth do tipo aplicativo para computador. Salve o JSON **apenas localmente** em `data/google/credentials.json`.

```sh
mkdir -p data/google
chmod 700 data/google
chmod 600 data/google/credentials.json
.venv/bin/python scripts/connect_google_calendar.py connect
```

Autorize no navegador. O fluxo utiliza PKCE, `state` e retorno em loopback. Depois, com Ollama iniciado, execute a API:

```sh
BEBEL_AI_ENABLED=true BEBEL_AI_PROVIDER=ollama BEBEL_TOOLS_ENABLED=true \
  BEBEL_CALENDAR_SOURCE=google \
  .venv/bin/python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

A aplicação consulta somente a agenda `primary`, usando o escopo `calendar.events.readonly`. O escopo concedido pelo Google pode permitir leitura de outras agendas acessíveis; o código limita a consulta a `primary`. Títulos reais não retornam ao modelo para redação da resposta. Limite de três páginas de 100 eventos; sem resultado parcial ou substituição silenciosa por dados simulados em caso de falha.

Tokens ficam em `data/google/token.json`, em texto claro com permissões locais restritas, sem Keychain ou criptografia própria. Proteja a conta do computador e seus backups. Não use scripts de avaliação que salvam resultados com sua agenda real.

Para revogar:

```sh
.venv/bin/python scripts/connect_google_calendar.py revoke
```

Se a revogação remota falhar, o token local é preservado para nova tentativa. Apagar o arquivo sozinho não revoga o acesso remoto.

</details>

## Como as partes se conectam

```text
Interface TypeScript / Vite
         │ /api/messages → proxy local
         ▼
API FastAPI → valida entrada e configuração
         │
         ├── IA desligada → confirma recebimento
         └── Ollama / OpenAI → resposta limitada
                   │
                   └── Ferramentas (somente Ollama)
                         ├── tarefas fictícias
                         └── agenda simulada / Google somente leitura
```

O modelo propõe chamadas; a aplicação verifica nome, argumentos e limites antes de executar. Não existe execução de shell ou código gerado pelo modelo.

```text
backend/app/       API, configuração, provedores e ferramentas
backend/tests/     testes determinísticos com provedores simulados
frontend/src/      interface, estados, animação e assets otimizados
scripts/           OAuth e avaliações locais opcionais
reports/           evidências de avaliação com dados simulados
img_marca/         vetores usados pela interface e documentação
docs/             imagens e orientações de publicação
```

## Verificação

Na raiz, sem precisar ativar IA ou conectar contas:

```sh
.venv/bin/python -m pytest
.venv/bin/python -m pip check
```

No frontend:

```sh
cd frontend
npm test
npm run build
```

Os testes do backend usam transportes simulados. Avaliações reais do modelo em `scripts/` são opcionais, exigem Ollama e não equivalem à cobertura dos testes determinísticos. Evidências e ressalvas estão em [reports/](reports/).

## Segurança e privacidade

- IA e ferramentas desligadas por padrão; agenda simulada até escolha explícita.
- Credenciais, tokens, `.env`, dados, bancos, logs e materiais pessoais excluídos do Git.
- Chaves nunca pertencem ao frontend, ao README ou a capturas de tela.
- API e interface vinculadas a `127.0.0.1`. **Não há autenticação para exposição pública**; publicação do código não é autorização para hospedar a API em rede.
- Conteúdo externo é dado não confiável. Ações externas sensíveis futuras exigirão aprovação vinculada aos argumentos exatos, idempotência e recuperação de falhas.

Antes de publicar alterações, confira o [guia de publicação segura](docs/PUBLISHING.md). `.gitignore` não remove segredos já commitados; uma credencial exposta precisa ser revogada.

## Documentação

| Documento | Conteúdo |
| --- | --- |
| [PROJECT.md](PROJECT.md) | Requisitos e escopo |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Decisões e desenho do sistema |
| [DESIGN.md](DESIGN.md) | Direção visual |
| [ROADMAP.md](ROADMAP.md) | Marcos concluídos e próximos passos |
| [PROGRESS.md](PROGRESS.md) | Registro cronológico; as entradas finais refletem o estado mais recente |
| [LEARNING.md](LEARNING.md) | Conceitos ligados ao código real |
| [CHANGELOG.md](CHANGELOG.md) | Alterações realizadas |
| [frontend/README.md](frontend/README.md) | Detalhes da interface |

As fontes distribuídas em `frontend/src/assets/fonts/` acompanham seus arquivos de licença. Marca, mascote e gráficos têm origens distintas; este repositório não concede automaticamente licença de reutilização desses materiais. Não há licença geral de código definida nesta etapa.

---

<p align="center"><strong>bebel.</strong> · Construída aos poucos, com cuidado em cada detalhe.</p>
# bebel-assistance
