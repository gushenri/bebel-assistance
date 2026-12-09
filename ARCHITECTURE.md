# Arquitetura da Bebel

## Estado

Proposta inicial de 09/12/2026 para orientar a implementação incremental. Ambiente local e primeira rota HTTP implementados; agente e integrações ainda não implementados. A stack de aplicação continua ajustável.

## Estratégia: monólito modular local

Uma aplicação e um processo inicialmente, com módulos separados por responsabilidade. Isso permite aprender o fluxo completo sem operar rede de serviços, filas e deploys independentes. Separar responsabilidades em arquivos não exige criar microserviços.

```text
Usuário → API local (FastAPI) → Orquestrador → Cliente do modelo → API de LLM
                                    ↕
                        Registro de ferramentas
                                    ↓
                        Validação e autorização
                                    ↓
                       Ferramenta de tarefas fictícias
                                    ↓
                       Resultado volta ao orquestrador
                                    ↓
                       Modelo recebe o resultado
                                    ↓
                            Resposta ao usuário

Orquestrador ↔ histórico/contexto (SQLite na etapa de persistência)
Eventos, limites e tratamento de falhas atravessam todo o fluxo.
```

## Responsabilidades

- **API:** contrato HTTP, validação de entrada e tradução de erros. Começa vinculada à interface de loopback.
- **Orquestrador:** monta contexto, chama modelo, interpreta pedidos de ferramenta e controla o ciclo e seu encerramento.
- **Cliente do modelo:** concentra comunicação com o provedor e mapeamento de respostas e erros. Começar com um módulo; uma interface abstrata só quando houver necessidade concreta.
- **Ferramentas:** funções com nome, descrição, contrato de argumentos e resultado. Operações explícitas e pequenas.
- **Política de execução:** verifica ferramenta permitida, argumentos, usuário e aprovação necessária antes da execução. Prompt não substitui essa verificação.
- **Persistência:** armazena histórico e, depois, memórias selecionadas e ações. Dados armazenados só entram no contexto quando recuperados pela aplicação.

## Fluxo e limites

1. Receber texto e identificar conversa.
2. Selecionar instruções, histórico limitado e dados necessários; não enviar todo o banco.
3. Oferecer somente ferramentas permitidas no contexto atual.
4. Receber resposta final ou pedido estruturado de ferramenta.
5. Verificar limites e validar nome e argumentos; aplicar autorização fora do modelo.
6. Executar com prazo máximo e registrar resultado ou falha.
7. Devolver resultado ao modelo vinculado à chamada original.
8. Repetir até resposta final ou limite; falhas e limites produzem estado explícito.

Proposta inicial de limites: no máximo três chamadas ao modelo por solicitação, ferramentas de leitura apenas e limite de saída configurado. Valores de tempo e orçamento serão definidos na integração. Limitar tokens e iterações reduz exposição a custo, mas estimativa local não substitui medição do provedor.

## Decisões propostas e alternativas

| Tema | Recomendação | Alternativa e troca envolvida | Quando rever |
| --- | --- | --- | --- |
| Backend | Python | TypeScript permitiria compartilhar linguagem com frontend; Python mantém o foco do percurso solicitado em backend e IA | Se a preferência do autor mudar |
| API | FastAPI quando chegarmos a HTTP | CLI exige menos conceitos e pode servir ao primeiro experimento; Flask também atende, mas requer compor mais validação e documentação | Revisão da fase 2 |
| LLM | Um provedor via SDK oficial, OpenAI como candidata inicial | Modelo local oferece controle de execução, mas exige hardware e avaliação próprios; outros provedores devem ser comparados com as mesmas tarefas | Antes de chamadas pagas |
| Agente | Ciclo explícito em Python | Framework reduz código auxiliar, mas pode esconder estado, limites e erros que queremos estudar | Quando repetição concreta justificar |
| Persistência | SQLite para histórico local | PostgreSQL oferece mais recursos para implantação e concorrência; exige operar outro serviço e migração não é automática | Antes de uso concorrente/nuvem |
| Testes | pytest na implementação | unittest evita dependência extra, com estilo mais verboso; ambos atendem | Fase 1 |
| Frontend | Adiado | Next.js/TypeScript/Tailwind acrescentam outra aplicação; serão avaliados na fase 9 | Necessidade de dashboard/PWA |
| Automação | Fluxos explícitos; agendador só na fase 8 | n8n ajuda fluxos visuais, mas adiciona operação e pode duplicar regras | Primeiras rotinas programadas |
| Infraestrutura | Ambiente virtual e execução local | Docker favorece reprodução, com custo de configuração; AWS implica operação, permissões e cobrança | Antes de deploy |

FastAPI oferece validação e documentação de API baseada em OpenAPI. SQLite funciona sem processo servidor separado. Fontes: [FastAPI](https://fastapi.tiangolo.com/features/), [sqlite3](https://docs.python.org/3/library/sqlite3.html).

## Organização futura — criar conforme a necessidade

```text
backend/
  app/
    main.py          # composição da aplicação
    api/             # entrada HTTP
    agent/           # orquestração e contexto
    tools/           # operações permitidas
    integrations/    # cliente LLM; Gmail quando necessário
    storage/         # acesso a dados quando existir persistência
  tests/
```

Os oito documentos permanecem na raiz. Não criar agora pastas vazias, repositórios genéricos, camadas abstratas ou um serviço para cada módulo.

## Evolução segura

- Começar com dados fictícios e leitura apenas.
- Na primeira escrita, modelar estados proposta → aguardando aprovação → aprovada → executando → concluída/falhou. Vincular aprovação aos argumentos exatos, identidade e validade; invalidar se houver mudança.
- Antes de efeitos externos, definir idempotência, tratamento de resultado incerto e conciliação para não repetir ações cegamente.
- Segredos no ambiente ou armazenamento apropriado, nunca em prompt ou Git; OAuth quando a integração exigir.
- Antes de publicação em rede, adicionar autenticação e autorização; localhost não torna conteúdo recebido confiável.
- Registrar metadados úteis; minimizar conteúdo pessoal em logs. Definir retenção, exclusão e backup antes de dados reais.
- Não começar com múltiplos agentes, banco vetorial, Kubernetes, Redis ou filas sem uma necessidade demonstrada.

Referências técnicas: [function calling](https://developers.openai.com/api/docs/guides/function-calling) e [estado de conversa](https://developers.openai.com/api/docs/guides/conversation-state). Confirmar APIs e versões novamente na implementação.

## Decisão adotada — ambiente local (09/12/2026)

- Python da série 3.13, já disponível na máquina; validação feita com 3.13.9. O Python padrão do sistema observado era 3.14.1. Fixar a série evita trocar de runtime inadvertidamente entre terminais.
- Ambiente isolado pela biblioteca padrão `venv`; sem instalar gerenciador adicional nesta etapa.
- `pyproject.toml` na raiz para metadados e futuras dependências. Sem backend de empacotamento enquanto não há pacote para instalar.
- Git local na branch `main`; regras de exclusão para configuração privada, ambiente, caches e dados. Remoto será configurado quando solicitado.
- Nenhuma dependência externa da aplicação foi instalada. Versões transitivas serão registradas ao introduzir a primeira dependência.

## Decisão adotada — primeira API (09/12/2026)

- Pacote `app` em `backend/app`, instalado em modo editável com setuptools; testes em `backend/tests`.
- FastAPI compõe a aplicação em `main.py`. Uvicorn executa o servidor ASGI em loopback.
- `GET /health` responde HTTP 200 e `{"status":"ok"}`. Contrato de saída definido por modelo Pydantic com valor literal; não é verificação de prontidão de dependências externas.
- Não há corpo de entrada na rota de saúde. A entrada de mensagens foi adicionada no incremento descrito abaixo.
- Rotas e modelos pequenos permanecem em main.py. Extrair módulos quando houver responsabilidades adicionais que justifiquem a separação.
- pytest e HTTPX/ASGITransport verificam o contrato HTTP sem rede. Lock de desenvolvimento registra versões transitivas; não inclui o pacote local editável.
- Este incremento não chama IA, usa credenciais, acessa banco ou faz requisições externas ao atender `/health`.

## Decisão adotada — recebimento de mensagens (09/12/2026)

- `POST /messages` recebe `MessageRequest` com `message` obrigatório, string estrita de 1 a 4.000 caracteres; não converte números ou booleanos em texto.
- Limite aplicado ao texto original. Validador rejeita conteúdo composto apenas por whitespace reconhecido por `str.strip`, sem modificar o texto aceito. Não há normalização silenciosa.
- Campos desconhecidos são proibidos. O cliente não pode ativar IA enviando uma propriedade adicional.
- HTTP 200 retorna `MessageResponse`: status `received`, detalhe explícito de IA desconectada e `ai_enabled: false`. Não usamos 201 (nada persistido) nem 202 (nenhum processamento agendado).
- Entrada inválida segue o contrato padrão FastAPI de HTTP 422 com `detail`; sem criar um sistema de erros customizado neste incremento.
- Mensagens não são persistidas, devolvidas na confirmação nem enviadas externamente. Erros padrão de validação podem conter o valor inválido na resposta ao próprio cliente; não registrar corpos indiscriminadamente.
- O limite do campo é uma regra do contrato, não um limite total do corpo HTTP ou defesa completa contra abuso. Controles de rede, autenticação e limites globais serão definidos antes de exposição remota.
- Sem dependências novas. Agente, persistência e provedor continuam adiados.

## Decisão adotada — integração de texto com IA (09/12/2026)

- `config.py` lê configuração de variáveis de ambiente via Pydantic; IA desativada por padrão, sem modelo padrão e sem leitura automática de .env. Chave representada por SecretStr, sem exibição em repr.
- `integrations/openai_client.py` concentra SDK oficial, instruções da Bebel, timeout, mapeamento de falhas e resultado tipado. Não introduzimos framework de agentes ou interface genérica de provedores.
- `POST /messages` preserva confirmação offline. Com ativação explícita, chave e modelo, faz uma chamada assíncrona à Responses API e retorna texto, modelo e tokens de uso quando disponíveis.
- Uma chamada por requisição, max_retries=0, store=false, sem ferramentas, histórico ou previous_response_id. URL da API oficial explícita para não herdar outro endpoint de uma variável genérica.
- Prazo global com asyncio.timeout e timeout do SDK; limite de saída configurado e limitado a 1024 tokens. Falhas não são apresentadas como confirmação offline.
- HTTP 502: provedor/saída incompleta; 503: configuração, autenticação, cota e conexão; 504: timeout. Erros não expõem mensagens privadas do SDK.
- Logging de metadados da resposta inclui duração e tokens sem conteúdo. Não há orçamento acumulado implementado. Tokens não equivalem a custo sem conhecer a tarifa do modelo, modalidade e condições da conta.
- SDK usa HTTPX2 nesta versão. Testes existentes usam HTTPX e os do provedor usam HTTPX2/MockTransport; ambos estão declarados. Nenhuma migração sem necessidade dos testes anteriores.
- Testes têm ambiente isolado e bloqueiam criação de cliente sem simulação. Nenhuma chamada real foi feita; chave, modelo e orçamento seguem pendentes.

## Experimento local — Ollama (09/12/2026)

O usuário escolheu experimentar Qwen3 4B no MacBook Air M4 com 16 GiB de memória física. Ollama 0.40.14 instalado por Homebrew; servidor de teste vinculado a 127.0.0.1:11434, recursos de nuvem desativados, contexto 4096 e uma requisição paralela. Nenhum serviço de login configurado.

O teste independente em scripts/test_local_model.py usa urllib da biblioteca padrão e ignora proxies para a conexão de loopback. Avalia respostas e registra duração, carregamento, tokens e memória reportada pelo Ollama. Esses valores não representam consumo total do sistema nem benchmark universal.

Este experimento não troca o provedor da API da Bebel. A integração local à rota /messages é um incremento posterior; OpenAI permanece desativada por padrão e nenhuma credencial é necessária para o modelo local.
