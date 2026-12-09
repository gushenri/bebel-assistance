# Bebel — assistente pessoal de IA

Projeto de assistente pessoal construído incrementalmente como formação prática em engenharia de software e inteligência artificial.

**Estado em 09/12/2026:** API local com rota de saúde, entrada de mensagens e testes automatizados. Integração de texto com OpenAI implementada e testada por simulação, desativada por padrão. Ainda não há memória ou ferramentas.

## Ambiente local

Pré-requisitos: Python 3.13 (validado localmente com 3.13.9) e Git. Use uma versão corrigida da série 3.13 ao preparar outra máquina; a versão validada aqui não é uma recomendação de patch mais recente.

Na pasta do projeto:

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python --version
python -m pip install -r requirements-dev.lock
python -m pip install --no-build-isolation --no-deps -e .
python -m pip check
```

O ambiente `.venv` já foi criado nesta máquina; para usá-lo em um novo terminal, basta executar `source .venv/bin/activate`. Para sair, use `deactivate`. Também é possível chamar `.venv/bin/python` diretamente, sem ativação.

`pyproject.toml` declara as dependências diretas e a configuração do pacote. `requirements-dev.lock` registra as versões exatas das dependências diretas e transitivas do ambiente de desenvolvimento validado com Python 3.13 no macOS. A instalação editável (`-e .`) registra o pacote local e permite refletir alterações sem reinstalá-lo. Os comandos de execução e teste também indicam explicitamente a pasta `backend`, evitando depender da descoberta automática do pacote. O lock inclui setuptools, usado para essa instalação; por isso usamos `--no-build-isolation --no-deps` após instalar o lock. Ao mudar de plataforma ou Python, validar novamente as dependências.

`.python-version` comunica a série de Python a gerenciadores compatíveis; não instala nem troca o Python sozinho. `.gitignore` exclui ambiente virtual, caches, credenciais e dados locais do Git. Essas exclusões não criptografam arquivos nem removem segredos já versionados.

O repositório Git é local, com branch `main`. Nenhum repositório remoto ou publicação no GitHub foi configurado. Para inspecionar alterações:

```sh
git status
git diff
```

## Executar a API

A partir da raiz, com as dependências instaladas:

```sh
.venv/bin/python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

- Saúde: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health), com resposta `{"status":"ok"}` e status HTTP 200.
- Documentação interativa: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).
- Contrato OpenAPI: [http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json).

O processo fica no terminal; encerre com `Ctrl+C`. Vincular a `127.0.0.1` limita o acesso à própria máquina. `/health` verifica apenas que a API responde, sem consultar banco ou provedor de IA. A raiz `/` não possui rota e retorna 404. A interface `/docs` usa recursos de CDN e pode precisar de internet no navegador; `/health` não depende dela.

## Enviar uma mensagem

Se o servidor já estava aberto antes desta alteração, encerre com `Ctrl+C` e execute novamente o comando acima. O comando atual não recarrega alterações automaticamente.

Em `/docs`, abra **POST /messages**, clique em **Try it out**, informe o JSON e clique em **Execute**. Também é possível usar outro terminal:

```sh
curl -i http://127.0.0.1:8000/messages \
  -H 'Content-Type: application/json' \
  -d '{"message":"Bebel, organize minhas tarefas"}'
```

Resposta HTTP 200 com IA desativada:

```json
{
  "status": "received",
  "detail": "Mensagem recebida. A IA ainda não está conectada.",
  "ai_enabled": false
}
```

O campo `message` é obrigatório e deve ser texto de 1 a 4.000 caracteres, incluindo espaços e quebras de linha na contagem. Não pode conter apenas espaços, tabulações ou quebras de linha. O limite conta pontos de código Unicode, não bytes ou tokens. O texto não é alterado; campos extras são rejeitados.

Corpo fora do contrato ou JSON malformado retorna HTTP **422**, com uma lista de problemas no campo `detail`. Por exemplo, `{"message":"   "}` é inválido. Esse é o formato padrão de validação do FastAPI; algumas mensagens técnicas de erro aparecem em inglês.

Com a IA desativada (padrão), a operação apenas confirma o recebimento. Quando habilitada explicitamente no servidor, envia o texto à OpenAI e retorna a resposta. Em ambos os casos, não salva histórico, não agenda trabalho e não usa ferramentas. O status 200 não significa que uma tarefa solicitada foi executada. Abrir `/messages` pela barra do navegador envia GET, não POST; use `/docs` ou o comando acima.

## Integração com IA — preparada, ainda desativada

O SDK oficial usa a Responses API. Nenhuma chamada real foi feita na implementação; o teste do provedor usa transporte simulado e chave fictícia.

| Variável | Padrão | Função |
| --- | --- | --- |
| BEBEL_AI_ENABLED | false | Autoriza o servidor a fazer chamadas reais quando true |
| OPENAI_API_KEY | ausente | Chave privada da plataforma OpenAI API |
| OPENAI_MODEL | vazio | ID do modelo escolhido; não há escolha automática |
| BEBEL_MAX_OUTPUT_TOKENS | 256 | Limite por resposta, entre 16 e 1024 |
| BEBEL_AI_TIMEOUT_SECONDS | 20 | Prazo de uma chamada, entre 1 e 60 segundos |

`.env.example` documenta as variáveis, sem credenciais reais. O programa lê variáveis exportadas no ambiente do servidor; **não carrega `.env` automaticamente**. O servidor precisa ser reiniciado após mudar suas variáveis de ambiente.

Para continuar sem custos de IA, não ative BEBEL_AI_ENABLED. Antes da ativação, escolher modelo e orçamento e configurar limites na plataforma. Não enviar a chave pelo chat, não colocá-la no código nem no frontend.

Depois dessas decisões, a chave pode ser fornecida privadamente no terminal zsh do servidor:

```sh
read -rs 'OPENAI_API_KEY?Cole a chave da API (entrada oculta): '
export OPENAI_API_KEY
```

Exporte também OPENAI_MODEL com o ID escolhido e BEBEL_AI_ENABLED=true somente quando quiser permitir chamadas pagas, depois inicie a API. Para desativar, exporte BEBEL_AI_ENABLED=false e reinicie o servidor. Esta etapa não escolheu um modelo nem autorizou gasto.

No modo habilitado, a resposta HTTP 200 tem status `replied`, campo `reply`, `ai_enabled: true`, `model` e contagens `input_tokens` e `output_tokens` informadas pelo provedor (ou null se ausentes). Cada mensagem é independente; não há memória nem ações em contas externas.

Falhas são explícitas: 502 para erro do provedor ou resposta incompleta/sem texto; 503 para configuração, autenticação, conexão ou cota; 504 para timeout. Detalhes privados do provedor não são devolvidos. Resposta incompleta e timeout podem ter consumido tokens; repetir manualmente pode gerar outro custo.

### Custos e limites

A chave é criada na [plataforma de API](https://platform.openai.com/api-keys). Cobrança de API é separada do ChatGPT; eventuais créditos promocionais dependem da conta. O login do Codex não configura uma chave para a Bebel. Referências: [chaves](https://help.openai.com/en/articles/4936850-where-do-i-find-my-openai-api-key) e [cobrança](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform).

O custo de texto depende dos tokens de entrada e saída e das tarifas do modelo. Tokens incluem instruções enviadas pela aplicação e podem incluir raciocínio na saída conforme o modelo; não equivalem a caracteres. Preços são apresentados em USD, e o custo em reais depende da conversão e cobrança aplicáveis. Consulte a [tabela oficial](https://developers.openai.com/api/docs/pricing).

Os controles locais fazem uma chamada por mensagem, sem retentativa automática, com limite de saída e prazo máximo. Eles **não implementam teto acumulado em reais/dólares**, nem limitam o número total de mensagens ou chamadas simultâneas.

Para controle financeiro na plataforma, configurar limite de gasto e conferir se **Enforce a hard limit** está ativo; um alerta sozinho não bloqueia chamadas. Limite mensal por chave também pode estar disponível. A aplicação da restrição pode ter atraso. Ver [limites de projeto e chave](https://help.openai.com/en/articles/9186755-managing-projects-in-the-api-platform). Se comprar créditos pré-pagos, conferir a recarga automática; o saldo não é um corte instantâneo de consumo. Ver [pré-pago](https://help.openai.com/en/articles/8264644-setting-up-and-managing-prepaid-api-billing).

Usamos `store=false` para não solicitar armazenamento da resposta na Responses API; isso não elimina todas as políticas de retenção do provedor. Mensagens ativadas são enviadas externamente. Metadados de duração e tokens são registrados via logging INFO do módulo; conteúdo, resposta e chave não são registrados pelo módulo. A configuração de handlers/nível de logging é do executor e será ampliada na etapa de observabilidade.

## Experimento com IA local — Ollama e Qwen3 4B

Ollama foi instalado nesta máquina pelo Homebrew. O modelo escolhido para o experimento é `qwen3:4b`, quantizado Q4_K_M, com download de aproximadamente 2,5 GB. O arquivo do modelo fica fora do Git, em `~/.ollama/models`. A Bebel ainda não foi conectada a esse servidor: este é um teste independente. Resultado medido: duas respostas completas e uma truncada; veja [relatório](reports/OLLAMA_TEST.md).

Para instalar em outra máquina com Homebrew:

```sh
brew install ollama
```

Para iniciar apenas no próprio Mac, sem recursos de nuvem ou serviço automático de login:

```sh
OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1 OLLAMA_CONTEXT_LENGTH=4096 OLLAMA_NUM_PARALLEL=1 ollama serve
```

Se o servidor já estiver rodando nessa porta, não abra outro. Em outro terminal:

```sh
ollama pull qwen3:4b
ollama run qwen3:4b
```

O download requer internet; a geração com esse modelo baixado é local, sem chave ou tarifa de API. No chat de terminal, `/bye` encerra a conversa; `ollama stop qwen3:4b` descarrega o modelo da memória. Para encerrar o servidor manual, use Ctrl+C no terminal que executa `ollama serve`.

Experimento reproduzível, a partir da raiz do projeto:

```sh
.venv/bin/python scripts/test_local_model.py
ollama ps
```

O script usa somente a API de loopback, dados fictícios, contexto de 4096 tokens, máximo de 768 tokens de geração e pensamento ativado, separado da resposta final. O limite inclui o raciocínio. Salva respostas e métricas em `reports/ollama-qwen3-4b.json`. Uma nova execução substitui esse relatório. É um experimento manual, separado da suíte pytest, sem instalação automática ou download automático de modelo. Se uma resposta terminar vazia ou truncada, preserva o relatório e retorna erro. Os testes anteriores com pensamento desativado ficaram truncados; os registros estão em reports/. O teste atual não deve ser interpretado como garantia de respostas completas.

Ollama usa `11434`; a API da Bebel usa `8000`. Nesta etapa, a rota da Bebel continua com a OpenAI desativada por padrão e não encaminha pedidos para o Ollama.

**Nota do ambiente:** a instalação Homebrew do Ollama trouxe Python 3.15 como dependência e mudou o comando global `python3` nesta máquina. Use `.venv/bin/python` para a Bebel ou `python3.13` para recriar seu ambiente; a `.venv` existente continua na série 3.13.

Referências: [Ollama no macOS](https://docs.ollama.com/macos), [modelo](https://ollama.com/library/qwen3:4b) e [API de chat](https://docs.ollama.com/api/chat).

## Verificar

```sh
.venv/bin/python -m pytest
.venv/bin/python -m pip check
```

Os testes em `backend/tests/` passam pela aplicação HTTP em memória, sem abrir porta nem acessar serviços externos. Cobrem saúde, recebimento offline, validação, resposta de IA simulada, parâmetros enviados ao SDK, erros, timeout, limites e ausência de exposição de segredos. A suíte bloqueia criação de cliente real sem transporte simulado.

## Começar ou retomar

1. Ler [PROGRESS.md](PROGRESS.md) para o estado atual.
2. Consultar os conceitos em [LEARNING.md](LEARNING.md).
3. Consultar a [arquitetura](ARCHITECTURE.md) e o [roadmap](ROADMAP.md) para orientar a implementação.

## Documentação

| Arquivo | Conteúdo |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Regras de colaboração, ensino, engenharia e segurança |
| [PROJECT.md](PROJECT.md) | Objetivos, escopo e critérios do MVP |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Componentes, fluxo, alternativas e decisões propostas |
| [ROADMAP.md](ROADMAP.md) | Fases, entregas e critérios de passagem |
| [PROGRESS.md](PROGRESS.md) | Progresso e próxima tarefa |
| [LEARNING.md](LEARNING.md) | Conceitos e explicações do funcionamento do sistema |
| [CHANGELOG.md](CHANGELOG.md) | Histórico de alterações reais |

Modo padrão: **implementação direta com explicações durante o desenvolvimento**. Nenhuma funcionalidade é considerada implementada apenas por estar descrita aqui.
