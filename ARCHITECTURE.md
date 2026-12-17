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

## Decisão adotada — provedor local experimental (10/12/2026)

`AISettings.provider` aceita somente openai ou ollama; a rota seleciona um cliente explicitamente. Nenhum fallback automático. O cliente Ollama usa HTTPX2 assíncrono já instalado, agora dependência direta de execução, endpoint loopback e modelo Instruct fixados. Compartilha o resultado Completion, as instruções e o erro público existentes, sem framework ou interface genérica.

Cada chamada usa contexto 4096, saída limitada, prazo global, trust_env=false e redirects desativados. Não oferece ferramentas. O cliente valida tipos, modelo, papel assistant, conclusão stop, conteúdo não vazio e ausência de thinking/tool_calls. Isso valida o contrato, não a verdade do texto: o teste original de filtro falhou semanticamente. Nenhum tratamento por remoção silenciosa de raciocínio. Logs próprios contêm somente duração e tokens; não configurar logs HTTP detalhados com corpos.

Disponível apenas como conversa experimental em localhost. IA continua desligada por padrão. Timeout da aplicação não garante cancelamento imediato no servidor Ollama. Concorrência/fila é controlada pela configuração manual do Ollama, sem quota global implementada na Bebel. Sem memória, ferramentas ou ações externas neste incremento.

## Decisão adotada — ferramenta de tarefas fictícias (10/12/2026)

Ativação adicional BEBEL_TOOLS_ENABLED, false por padrão e restrita ao provedor Ollama. O contrato público de /messages é preservado. O cliente local conduz ciclo explícito de no máximo duas chamadas ao modelo e uma ferramenta; não há framework de agentes. A primeira chamada recebe schema gerado do modelo TaskFilters. O modelo pode responder diretamente ou solicitar uma função. Na segunda chamada não são oferecidas ferramentas, e qualquer nova solicitação é bloqueada.

`tools/tasks.py` contém três tarefas imutáveis e registro explícito de listar_tarefas. TaskFilters rejeita campos extras e tipos/valores inválidos; o executor procura somente no registro e valida antes de chamar o handler. O filtro combina categoria E status em Python, e retorna novas estruturas para evitar mutação dos dados. Apenas leitura fictícia, sem acesso ao sistema operacional ou rede. Erros da implementação são sanitizados.

O cliente valida envelope e conclusão antes de aceitar chamada. Rejeita ferramentas desativadas, tipo não function, nome desconhecido, argumentos inválidos e lotes de mais de uma chamada antes da execução. Falha interrompe o ciclo, sem enviar sucesso inventado. Resultado JSON é devolvido como role=tool com tool_name, associado à mensagem assistant contendo a chamada. Fluxo segue a [API de tool calling do Ollama](https://docs.ollama.com/capabilities/tool-calling).

Um prazo global envolve ambas as inferências; saída limitada por chamada, no máximo 2 vezes o limite no ciclo. Tokens são somados sem inventar uso ausente. Logs usam run_id aleatório, duração, status, nome fixo da ferramenta e tokens, sem argumentos, mensagem ou conteúdo de tarefas. O run_id não é persistido nem exposto como contrato público nesta etapa.

O filtro executado é determinístico; a interpretação do pedido e o texto final continuam probabilísticos. Dois casos reais passaram, mas não há garantia geral de fidelidade da resposta final nem suporte OpenAI para ferramentas. Não foram adicionados persistência, mutações ou retries.

## Decisão adotada — consultar_eventos simulada (10/12/2026)

Agenda somente leitura implementada em tools/events.py. EventQuery recebe datas como strings estritas com validação ISO canônica (YYYY-MM-DD), campos extras proibidos, intervalo positivo até 31 dias e fuso IANA verificado por zoneinfo da biblioteca padrão. Sem bibliotecas novas ou Google API.

O registro de despacho tools/registry.py oferece listar_tarefas e consultar_eventos explicitamente; cada módulo mantém validação própria antes do handler. O cliente Ollama usa as duas definições na primeira inferência e mantém o limite total de uma ferramenta, duas inferências e prazo compartilhado. Logs registram o nome permitido que foi efetivamente executado; não incluem intervalos ou conteúdo dos eventos.

O período é [meia-noite local inicial, meia-noite local final). Comparação de sobreposição ocorre em UTC, respeitando os offsets do fuso em cada data. A agenda de demonstração tem fuso America/Sao_Paulo; eventos de dia inteiro são delimitados nesse fuso, retornando datas com fim exclusivo. Eventos temporizados são retornados no fuso da consulta. Ocorrências recorrentes estão explicitamente expandidas, com IDs distintos e identificador de série; não há expansor RRULE ou tratamento Google de cancelamentos/exceções neste incremento.

O modelo é instruído a consultar antes de informar eventos, identificar simulação e pedir datas explícitas quando faltar período. A aplicação valida argumentos, mas não comprova semanticamente que o modelo escolheu o período correto ou respondeu fielmente. Testes da rota usam transporte simulado; avaliação com modelo real e OAuth continuam pendentes. Não há conexão Google, credenciais, armazenamento, escrita ou ações externas.

## Decisão adotada — referência temporal e períodos relativos (10/12/2026)

`calendar_time.py` fornece relógio UTC e resolução de hoje/amanha/esta_semana por datas locais. O cliente captura uma referência por requisição e injeta contexto temporal apenas no modo com ferramentas. O mesmo instante é passado como argumento interno do registro até events.execute; não é um campo aceito de argumentos produzidos pelo modelo.

EventQuery aceita um período relativo ou duas datas explícitas, rejeitando mistura e ausência de ambos. O modelo escolhe o modo; o código resolve o período no fuso IANA solicitado (padrão America/Sao_Paulo), mantendo validação de intervalo e sobreposição existentes. Semana tem início na segunda e fim exclusivo na segunda seguinte. Não há parser arbitrário de expressões de data nem reescrita de perguntas por regex.

Nos testes, o relógio é substituído por função controlada; em produção usa datetime.now(timezone.utc), sem referência congelada ou override pelo ambiente. O contexto é montado uma vez, evitando divergência na virada do dia durante as duas inferências. O capturador da avaliação registra somente dados fictícios, em relatório separado dos logs de produção.

## Decisão adotada — agenda fiel e adaptador Google (15/12/2026)

`EventQuery` aceita fim inclusivo convertido pelo código, mantendo fim exclusivo legado. Datas relativas continuam no resolvedor existente. Após `consultar_eventos`, o orquestrador retorna `render_events` diretamente: uma inferência, uma ferramenta, títulos externos fora do contexto do modelo. Exibe datas completas e offsets; datas de dia inteiro conservam fuso da agenda. Isso elimina reescrita probabilística dos resultados, mas não comprova a seleção semântica do período pelo modelo.

`BEBEL_CALENDAR_SOURCE` escolhe explicitamente simulated (padrão) ou google; fonte inválida falha, sem fallback. Adaptador REST usa HTTPX2 já instalado, agenda primary fixa, escopo calendar.events.readonly e campos mínimos. Google expande recorrências; até 3 páginas de 100, sem sucesso parcial. Execução em thread evita bloquear o event loop. Prazo global não cancela a thread imediatamente; cada HTTP tem timeout de 4 s e não há retries.

OAuth é CLI independente, nunca ferramenta do modelo: cliente desktop, loopback aleatório, state, PKCE S256, prazo de consentimento e endpoints fixos. Renovação valida concessão e preserva refresh token. Armazenamento local atômico, arquivos 600/diretório 700, proprietário verificado e symlinks recusados nos arquivos/diretório privado. Arquivos permanecem em texto claro, sem Keychain; não equivale a proteção contra comprometimento da conta local. Revogação remota precede remoção local. Sem dependências novas, histórico ou mutações de eventos. Conexão real ainda depende das credenciais e consentimento do usuário.

## Protótipo cinematográfico — 15/12/2026

Frontend independente em TypeScript sem framework, Vite para desenvolvimento/build e Three.js para a cena decorativa. Mascote e conteúdo acessível em HTML/CSS; WebGL somente decorativo. main.ts controla hash/pausa; scene.ts controla buffer, câmera, ponteiro e ciclo de renderização. Sem conexão com backend neste incremento. Servidor de desenvolvimento limitado ao loopback e diretórios frontend/img_marca; não expor a raiz ou credenciais. Fontes de sistema provisórias, assets locais, sem CDN de execução. Dependências adicionadas por necessidade do protótipo; sem framework de animação adicional.

## Refinamento cinematográfico — 15/12/2026

Cena decorativa evoluída no mesmo módulo scene.ts, com buffers compartilhados, física linear por partícula, shaders procedurais e três arcos compartilhando geometria. Luzes e material metálico introduzem profundidade; câmera faz aproximação inicial e parallax. Entrada de ponteiro ignorada fora da cena, em pausa e para toque. Recursos GPU explicitamente liberados; contexto perdido interrompe o loop e exibe aviso de recarga. Nenhuma dependência, API ou dado adicional.

## Abertura imersiva contínua — 15/12/2026

Campo decorativo agora usa amostragem por células do enquadramento com jitter e projeção por profundidade, reconstruída no resize. Buffers continuam reaproveitados; 1.700/4.200 partículas selecionadas no carregamento. Entrada é viewport único; body só bloqueia rolagem na abertura, liberando no painel. Removida seção sobre e shader de chão; arcos têm transparência para manter continuidade do ambiente.

## Redesign com novos gráficos e Figma — 15/12/2026

Redesign preserva TypeScript/Vite/Three.js e separação da API. Gráficos de img_marca são preservados; src/assets contém derivados WebP e fontes locais com licenças. Cena recebe camadas decorativas por referência e atualiza seus transforms junto ao campo de partículas. UI controla roteamento por hash para painel, conversa e preferências, com foco no título e modo demonstrativo explícito. Estados da mascote são seleção visual local. Conversa usa resposta fixa, textContent e limite de DOM; tarefas só alteram estado da página. Sem persistência nem chamada de API. Figma documenta composição editável em três frames; sem Code Connect. Fonte de continuidade: frontend/design/README.md.

## Mascote na conversa e universo ampliado — 15/12/2026

conversation-state.ts implementa ciclo local tipado independente do DOM, com callbacks de pose/resposta/interrupção e scheduler substituível nos testes. A produção usa setTimeout; gerações invalidam callbacks cancelados. Entrada de texto renova ociosidade sem publicar transições redundantes. main.ts integra campos, navegação e imagens pré-carregadas em camadas, com fallback explícito para imagens que falham. O canvas agora é irmão das superfícies, fixo à viewport; rota habilita na abertura/conversa e desabilita nas outras telas. IntersectionObserver apenas informa interseção, sem sobrescrever a habilitação da aplicação. Sem comunicação nova com backend ou serviços; o estado thinking descreve preparação simulada identificada, não inferência real.

## Overlays Lottie e revisão da interface — 15/12/2026

Decisão adotada: usar lottie-web light via import dinâmico para duas animações decorativas locais em SVG. brand-motion.ts coordena carregar, pausar, segmentar, ocultar e descartar o player; não controla a lógica da conversa. conversation-state.ts continua fonte dos estados e main.ts encaminha pose, rota e pausa. JSON transparente não contém assets externos nem expressões. Falha decorativa preserva conteúdo semântico e imagens originais. Three.js permanece em scene.ts; dimensões do ponteiro são armazenadas no resize para evitar leitura de layout a cada movimento. Sem API ou infraestrutura adicional. Rascunho vive no textarea entre rotas, com beforeunload condicional ao texto não enviado; não há persistência nova.

## Decisão adotada — landing contínua (15/12/2026)

Front-end passa de alternância hidden por hash para seções simultâneas em um main com âncoras nativas. Canvas Three.js persiste entre seções; IntersectionObserver ajusta intensidade do fundo e visibilidade funcional de conversa/Lottie. Não há novo roteador, dependência ou comunicação com backend. Estados de conversa e dados demonstrativos mantidos.

## Símbolo líquido — 16/12/2026

liquid-symbol.ts encapsula Paper Shaders 0.0.84 (Apache-2.0), importado dinamicamente sem mudar a stack. main.ts encaminha pausa e visibilidade da abertura. SVG local é pré-processado em textura para liquidMetalFragmentShader, montado em canvas WebGL2 independente com teto de 500.000 pixels. Recursos e URL de blob liberados; falhas mantêm SVG estático e perda de contexto abandona efeito. Nenhum upload ou serviço Paper é chamado pela integração.

## Modos visuais coordenados — 16/12/2026

main.ts distribui presença/afeto/descanso entre cena, material do símbolo e transição. scene.ts interpola uniform mood no loop existente, com aplicação imediata em pausa. liquid-symbol.ts usa coordenada horizontal normalizada pela largura armazenada, sem getBoundingClientRect por ponteiro; eventos ignorados em pausa, fora da abertura, aba oculta ou toque. brand-motion.ts monta scene-3 sem loop, pausa por visibilidade e libera o player no descarte. Nenhuma comunicação externa, framework ou dependência de runtime nova.

## Decisão adotada — Companion front-end (16/12/2026)

Preservados Vite/TypeScript sem migração para React. Estado visual em companion-state.ts, HTTP em agent-client.ts e composição/eventos em main.ts. Cinco camadas por responsabilidades e tokens CSS. Browser → proxy /api → FastAPI /messages → provedor configurado no servidor. Nenhum segredo no cliente. Respostas textuais por textContent, contrato HTTP validado, limite efêmero de 20 perguntas, sem persistência/contexto no servidor. AbortController encerra espera local, sem prometer cancelamento da operação no backend. Módulos não integrados não executam ações. CSS 2.5D substitui o carregamento de efeitos 3D para reduzir custo da presença contínua.

## Atmosfera isolada — 16/12/2026

ambient-motion.ts encapsula canvas, partículas, ponteiro, mola, ResizeObserver e ciclo de animação. Interface setMode/setPaused/dispose, sem acesso a dados da conversa. CSS anima imagens internas; JS aplica parallax aos invólucros. Canvas com fallback silencioso para ambiente CSS estático se contexto 2D indisponível. Recursos oficiais reutilizados, sem bibliotecas adicionais.
