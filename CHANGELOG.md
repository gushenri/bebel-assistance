# Histórico de alterações

## 2026-12-09

- Criados AGENTS.md, PROJECT.md, README.md, ARCHITECTURE.md, ROADMAP.md, PROGRESS.md, LEARNING.md e CHANGELOG.md.
- Registrados objetivos, modos de colaboração, proposta de MVP e alternativas de tecnologia.
- Preservadas as fases do roadmap, com testes e segurança transversais.
- Documentados os nove tópicos da aula inicial e uma atividade sem código, com critérios de verificação e dicas progressivas.
- Nenhuma funcionalidade de aplicação implementada; arquitetura e roadmap aguardam revisão do autor.

### Ajuste do modo de trabalho

- A pedido do usuário, substituído o modo Professor por implementação direta com explicações antes e durante cada etapa.
- Removidos exercícios, avaliações e espera pela tentativa do usuário como condições para avançar.
- Atualizados regras, requisitos, apresentação, arquitetura, roadmap, progresso e registro conceitual. O registro histórico anterior descreve o formato original, agora substituído.
- Nenhum código de aplicação alterado.

### Preparação do ambiente local

- Criado ambiente `.venv` com Python 3.13.9 já instalado na máquina.
- Adicionados `.python-version`, metadados iniciais em `pyproject.toml` e regras de exclusão em `.gitignore`.
- Inicializado repositório Git local na branch `main`, sem remoto.
- Documentados uso, recriação do ambiente, decisões e próximo marco.
- Validados ambiente, configuração e exclusões; nenhuma dependência externa de aplicação instalada.

### Primeira API local

- Implementada rota `GET /health` em FastAPI, com resposta tipada e documentação OpenAPI.
- Adicionados Uvicorn, Pydantic, pytest e HTTPX; dependências e versões registradas no pyproject e no lock de desenvolvimento.
- Configurada descoberta explícita de `backend` nos comandos de execução e no pytest.
- Teste HTTP em memória passou sem avisos; verificação com servidor real confirmou saúde e OpenAPI. Servidor temporário encerrado.
- Atualizados instruções de uso, arquitetura, progresso e explicações. Nenhuma chamada de IA ou integração externa implementada.

### Entrada de mensagens

- Criada rota POST /messages com entrada obrigatória e tipada, limite de 4.000 caracteres, rejeição de whitespace puro e campos extras.
- Adicionada confirmação explícita de recebimento sem IA; nenhuma persistência ou ação externa.
- Preservado formato padrão HTTP 422 para erros de validação.
- Suíte completa: 18 testes passaram, incluindo saúde e os casos de sucesso, limite e falha da entrada de mensagens.
- Atualizados README, arquitetura, roadmap, progresso e explicações; nenhuma dependência nova.

### Integração de texto com OpenAI preparada

- Adicionados SDK oficial, configuração por ambiente e módulo de integração assíncrona via Responses API.
- Preservado modo offline por padrão; ativação explícita, chave e modelo são necessários para chamadas reais.
- Implementados limite de saída, prazo máximo, ausência de retries, resposta com uso e tratamento sanitizado de erros.
- Adicionados .env.example, testes com SDK real e transporte simulado, isolamento de credenciais e documentação de custos.
- 40 testes passaram; nenhuma chamada paga, compra ou configuração de credencial real realizada. Modelo, orçamento e teste real ainda pendentes.

### Experimento com Ollama e Qwen3 4B

- Instalado Ollama 0.40.14 pelo Homebrew e baixado Qwen3 4B Q4_K_M, sem uso de API paga.
- Homebrew trouxe Python 3.15.2 global; preservada a .venv Python 3.13.9 da aplicação, com 40 testes passando.
- Criado experimento reproduzível e relatórios de resposta, tempo, tokens e memória. Duas respostas completas e uma truncada; limitações registradas.
- Servidor restrito a loopback e nuvem desativada; nenhum serviço automático configurado. Modelo descarregado da memória ao final, servidor ocioso disponível.
- Nenhuma integração local adicionada à rota /messages; OpenAI continua desativada por padrão.
