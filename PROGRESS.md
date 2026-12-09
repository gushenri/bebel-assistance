# Progresso

Atualizado em 09/12/2026, horário de referência America/Sao_Paulo.

## Estado atual

- Modo: implementação direta com explicações antes e durante cada etapa; sem exercícios obrigatórios.
- Fase 0: documentação inicial organizada.
- Fase 1: ambiente local preparado com Python 3.13.9 e `.venv` isolado.
- Criados `.gitignore`, `.python-version` e `pyproject.toml` com metadados e sem dependências externas de aplicação.
- Git inicializado na branch `main`; sem remoto ou publicação no GitHub.
- README atualizado com comandos para recriar e ativar o ambiente.
- Nenhuma API, banco, integração, credencial ou infraestrutura em nuvem configurados.

## Próximo passo de desenvolvimento

Fase 2: criar uma API local mínima com FastAPI e endpoint de saúde. Explicar entrada HTTP, composição da aplicação, resposta e teste. Adicionar somente as dependências necessárias, registrando versões reproduzíveis.

## Decisões pendentes

- Selecionar modelo, orçamento e política de dados antes de chamadas pagas e dados reais.
- Configurar remoto GitHub quando solicitado.

## Verificação deste incremento

Confirmados Python 3.13 no ambiente, isolamento de pacotes globais, metadados TOML válidos e `pip check` sem dependências quebradas. Verificadas regras de exclusão do Git para ambiente, credenciais e dados locais, mantendo arquivos de projeto visíveis. Sem testes de aplicação nesta etapa: ainda não existe código executável do produto.
