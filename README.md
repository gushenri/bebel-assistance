# Bebel — assistente pessoal de IA

Projeto de assistente pessoal construído incrementalmente como formação prática em engenharia de software e inteligência artificial.

**Estado em 09/12/2026:** API local com rota de saúde, entrada de mensagens e testes automatizados. Ainda não há banco de dados nem integração com IA ou outros serviços.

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

Resposta HTTP 200:

```json
{
  "status": "received",
  "detail": "Mensagem recebida. A IA ainda não está conectada.",
  "ai_enabled": false
}
```

O campo `message` é obrigatório e deve ser texto de 1 a 4.000 caracteres, incluindo espaços e quebras de linha na contagem. Não pode conter apenas espaços, tabulações ou quebras de linha. O limite conta pontos de código Unicode, não bytes ou tokens. O texto não é alterado; campos extras são rejeitados.

Corpo fora do contrato ou JSON malformado retorna HTTP **422**, com uma lista de problemas no campo `detail`. Por exemplo, `{"message":"   "}` é inválido. Esse é o formato padrão de validação do FastAPI; algumas mensagens técnicas de erro aparecem em inglês.

Esta operação apenas confirma o recebimento durante a requisição: não salva histórico, não agenda trabalho e não chama IA ou ferramentas. O status 200 não significa que uma tarefa solicitada foi executada. Abrir `/messages` pela barra do navegador envia GET, não POST; use `/docs` ou o comando acima.

## Verificar

```sh
.venv/bin/python -m pytest
.venv/bin/python -m pip check
```

Os testes em `backend/tests/` passam pela aplicação HTTP em memória, sem abrir porta nem acessar serviços externos. Cobrem saúde, recebimento explícito sem IA, limites, tipos inválidos, espaços, campos extras e JSON malformado.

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
