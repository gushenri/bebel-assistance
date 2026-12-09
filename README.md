# Bebel — assistente pessoal de IA

Projeto de assistente pessoal construído incrementalmente como formação prática em engenharia de software e inteligência artificial.

**Estado em 09/12/2026:** base local preparada com Python 3.13, ambiente virtual e Git. Ainda não há API, banco de dados ou integração com serviços externos.

## Ambiente local

Pré-requisitos: Python 3.13 (validado localmente com 3.13.9) e Git. Use uma versão corrigida da série 3.13 ao preparar outra máquina; a versão validada aqui não é uma recomendação de patch mais recente.

Na pasta do projeto:

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python --version
python -m pip check
```

O ambiente `.venv` já foi criado nesta máquina; para usá-lo em um novo terminal, basta executar `source .venv/bin/activate`. Para sair, use `deactivate`. Também é possível chamar `.venv/bin/python` diretamente, sem ativação.

Não há dependências externas da aplicação nesta etapa. `pyproject.toml` registra os metadados e a série de Python aceita; a configuração de instalação e as dependências serão adicionadas junto da API. Não execute `pip install .` nesta etapa.

`.python-version` comunica a série de Python a gerenciadores compatíveis; não instala nem troca o Python sozinho. `.gitignore` exclui ambiente virtual, caches, credenciais e dados locais do Git. Essas exclusões não criptografam arquivos nem removem segredos já versionados.

O repositório Git é local, com branch `main`. Nenhum repositório remoto ou publicação no GitHub foi configurado. Para inspecionar alterações:

```sh
git status
git diff
```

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
