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

## 2026-12-10

- Investigada a falha de desativação do raciocínio: o modelo instalado é Qwen3-4B-Thinking-2507, somente thinking, confirmado por metadados e documentação oficial.
- Adicionados diagnóstico reproduzível e relatório de dois testes locais de 192 tokens; ambos truncaram com raciocínio no conteúdo.
- Atualizados progresso, roadmap e conceitos. Modelo descarregado e servidor temporário encerrado; nenhuma integração, dependência ou download novo.

### Avaliação Instruct e conversa local experimental

- Baixado Qwen3 4B Instruct 2507 Q4_K_M; identidade conferida, três casos avaliados em duas rodadas e relatórios preservados. Erro semântico no filtro original registrado; condição explícita acertou.
- Implementada opção Ollama na rota /messages com modelo/endpoint fixados, sem proxies, ferramentas, redirects ou retries; saída limitada, prazo global e falhas sanitizadas.
- Preservados modo offline por padrão e opção OpenAI. HTTPX2 existente declarado como dependência direta, sem instalação de biblioteca nova.
- 58 testes passaram; fluxo real da rota até o Ollama retornou HTTP 200. Modelo descarregado e servidor temporário encerrado; documentação de uso e limitações atualizada.

### Consulta de tarefas fictícias por ferramenta

- Implementados registro explícito, schema de filtros e executor validado de listar_tarefas, somente leitura de três tarefas fictícias.
- Adicionado ciclo local de até duas inferências e uma execução com prazo global compartilhado, uso somado, erros sanitizados e logs com run_id sem conteúdo.
- Ativação separada BEBEL_TOOLS_ENABLED, desligada por padrão e restrita a Ollama. Caminhos offline e de conversa preservados.
- Testes de política, filtro, falhas, limites e prazo; duas consultas reais corretas registradas em reports/ollama-task-tools.json. Modelo descarregado e servidor temporário encerrado.
- Sem dependências novas, ações externas, persistência ou mutações de dados reais.

Verificação final do incremento: 76 testes passaram (18 específicos de ferramentas); git diff --check sem erros.

### Agenda simulada somente leitura

- Implementada consultar_eventos com validação estrita de datas ISO, fuso IANA e intervalo de até 31 dias; rejeita campos extras.
- Adicionados eventos simulados temporizados, noturnos, de dia inteiro e ocorrências recorrentes previamente expandidas; seleção por sobreposição e conversão de fuso.
- Criado despacho explícito compartilhado de ferramentas; integrado ao cliente Ollama sem ampliar limites do ciclo. Logs refletem o nome permitido executado e não incluem dados da agenda.
- Testados filtros, limites exatos, lista vazia, fusos, transição de horário de verão, recorrência simulada, argumentos inválidos, falhas sanitizadas e fluxo HTTP com modelo simulado.
- Sem Google/OAuth, credenciais, bibliotecas novas, chamadas externas ou execução de modelo real nesta etapa. Documentados próximos passos e limitações.

Verificação final da agenda simulada: 103 testes passaram, incluindo 27 novos testes de eventos; git diff --check sem erros.

### Avaliação local da agenda e períodos relativos

- Adicionado calendar_time.py com relógio UTC, contexto temporal do servidor e cálculo de hoje/amanha/esta_semana no fuso solicitado.
- EventQuery aceita período relativo ou datas explícitas, com exclusão mútua e validação antes do handler. Uma referência temporal por mensagem é compartilhada entre instruções e ferramenta.
- Criados 18 testes de datas relativas e script de avaliação de cinco casos explícitos e três relativos, com referência fixa apenas em testes.
- Avaliação real preserva argumentos/resultados fictícios em relatórios separados; identificou resposta incompleta, erro de fim inclusivo e duração inventada em uma rodada. Ajustadas instruções de concisão e apresentação, sem aumentar tokens ou retries.
- Sem OAuth, conexão Google, novas dependências, histórico ou dados reais. Limites do ciclo mantidos.

Resultado final dos passos 1 e 2: 121 testes passaram; avaliação real com 7/8 intervalos corretos e 3/3 períodos relativos resolvidos pelo código. Permanecem erro de fim inclusivo e ressalvas textuais em eventos noturnos/dia inteiro. Evidências e revisão manual em reports/CALENDAR_EVALUATION.md e calendar-*.json. Modelo descarregado e servidor temporário encerrado. Antes de confiar na agenda real, priorizar essas correções; OAuth não foi implementado.

## 2026-12-10 — Estrutura do front-end

- Criada `frontend/` com README inicial, ao lado de `backend/`.
- Registrado o estado nos documentos de continuidade; sem dependências ou código de interface.

## 15/12/2026

- Adicionado fim inclusivo com conversão no código e validação de modos conflitantes.
- Agenda passa a apresentação determinística, com datas/offsets completos e fuso explícito para dia inteiro; sem segunda inferência.
- Adicionado adaptador Google Calendar primary somente leitura, com campos mínimos, paginação limitada e falhas sem fallback/retries.
- Adicionada CLI OAuth desktop com PKCE/state/loopback, tokens privados, renovação e revogação. Nenhuma biblioteca nova.
- Adicionados testes simulados de API/OAuth e regressões de datas/apresentação. Conexão de conta real depende de JSON local e consentimento; não realizada nesta implementação.

## 15/12/2026 — Auditoria visual

- Inspecionados nove arquivos de img_marca, incluindo dimensões, canal alfa e aparência.
- Criado frontend/DESIGN_BRIEF.md com inventário, lacunas de marca/recorte, proposta de estados e checklist para o usuário.
- Registrada direção cinematográfica com Three.js; sem instalação de dependências ou código de interface.

## 15/12/2026 — Exploração de logo

- Definida pelo usuário a assinatura `bebel.`, sem “Assistance”, com rosa e “b” personalizado.
- Gerada prancha comparativa com quatro propostas em `img_marca/estudos/bebel-logo-opcoes-v1.png`; seleção e arte vetorial pendentes.

### Revisão visual — laço com pata

- Registrada rejeição dos quatro monogramas e nova direção solicitada pelo usuário.
- Gerada `img_marca/estudos/bebel-laco-pata-opcoes-v2.png` com quatro propostas; originais preservados e nenhuma versão final adotada.

### Marca — direção selecionada e refinamento horizontal

- Escolhida pelo usuário a opção 01: laço com pata central e leitura de infinito.
- Registrado o projeto como tributo à cachorrinha Bebel, conforme relato do usuário.
- Gerada prancha horizontal `img_marca/estudos/bebel-laco-infinito-horizontal-v3.png`, com fundos claro/escuro e aplicações de ícone; arte final pendente.

### Entrega vetorial da marca

- Criados `img_marca/bebel-logo-fundo-escuro.svg`, `bebel-logo-fundo-claro.svg`, `bebel-simbolo-rosa.svg` e `bebel-simbolo-marfim.svg`.
- Fundo transparente, letras em curvas próprias, sem imagens embutidas ou fontes externas. XML/estrutura validados e prévia clara conferida visualmente.

## Validação da conexão Google — 15/12/2026

Conexão OAuth Google Calendar refeita após inclusão da conta nos usuários de teste. Autorização salva e consulta real somente leitura validada, sem dados pessoais nos relatórios ou alteração de eventos.

## Referências do front-end — 15/12/2026

Atualizado briefing com escolhas confirmadas da mascote, abertura/painel, comportamento do ponteiro e três referências fornecidas pelo usuário; análise visual com limitações de mídia registradas.

## Protótipo cinematográfico — 15/12/2026

- Implementado primeiro front-end executável em TypeScript/Vite/Three.js com dependências e lockfile.
- Adicionadas abertura cinematográfica, Bebel oficial, marca SVG, partículas reativas, parallax e entrada suave.
- Adicionados layout móvel, pausa, preferência por movimento reduzido, suspensão da cena e fallback estático.
- Adicionada prévia navegável do painel sem acesso a dados ou API.
- Build/tipagem e revisão no navegador concluídos; peso dos assets e limites documentados.

## Refinamento cinematográfico — 15/12/2026

- Refinada abertura com arcos metálicos em 3D, luzes, névoa procedural e chão em perspectiva.
- Adicionadas camadas de poeira/bokeh, repulsão ampliada, giro, arrasto e brilho reativo ao mouse.
- Ajustadas aproximação inicial da câmera, revelação de conteúdo e vinheta.
- Mantidos pausa, movimento reduzido, controle de visibilidade e limpeza de recursos; sem dependências novas.
- Build/tipagem e inspeção desktop/móvel concluídos; desempenho em hardware móvel ainda não medido.

## Abertura imersiva contínua — 15/12/2026

- Abertura convertida em ambiente de tela única, sem seção inferior nem rodapé na entrada.
- Partículas redistribuídas por todo o enquadramento com projeção por profundidade e resize.
- Aumentada densidade; arcos atenuados, halo e chão marcado removidos da composição.
- Validados build/tipagem, pausa, painel e dimensões desktop/móvel; sem dependências novas.

## Redesign com novos gráficos e Figma — 15/12/2026

- Criado design editável no Figma (equipe Zela) com abertura desktop, móvel e painel.
- Refazidos layout, tipografia, navegação e painel do protótipo usando novos gráficos fornecidos.
- Criados derivados WebP transparentes, sem alterar originais; adicionadas fontes locais do guia e licenças OFL.
- Adicionados modos visuais da mascote, tarefas demonstrativas, chat local identificado e preferências de movimento.
- Removidos arcos genéricos do cenário; objetos selecionados recebem parallax/flutuação.
- Eventos da interface agora têm limpeza por AbortController; mensagens locais limitadas e inseridas como texto.
- Build e inspeção desktop/móvel passaram; sem dependências novas, publicação, API ou dados reais.

## Mascote na conversa e universo ampliado — 15/12/2026

- Adicionada Bebel à conversa com poses sleeping, curious, atenta e happy ligadas ao ciclo demonstrativo.
- Adicionados controle tipado de estados, inatividade, bloqueio de envio duplicado, cancelamento e proteção contra callbacks obsoletos.
- Adicionados nove testes com temporização controlada, sem dependências novas.
- Compartilhado canvas entre abertura e conversa; corrigida separação de habilitação/interseção.
- Aumentado campo para 3.000/8.000 partículas e reforçada interação com o mouse.
- Adicionados cinco gráficos e duas poses em WebP, preservando fontes originais.
- Ajustados cartão responsivo da mascote, pausa/movimento reduzido e entrada que não reinicia ao retomar movimento.
- Build/tipagem e inspeção de estados/layouts passaram. Nenhuma chamada Figma, operação Pets ou integração de IA realizada.

## Redesign com Web Design Guidelines e Lottie — 15/12/2026

Implementado novo layout para abertura, painel, conversa e preferências, preservando mascote oficial/laços ciano, paleta, partículas imersivas e estados existentes. Skill text-to-lottie de diffusionstudio/lottie instalada; dois overlays autorais locais (portal e aura por estado) validados no player oficial Skia/Skottie e integrados via lottie-web/SVG em chunk separado. Figma não usado. Revisão web-design-guidelines aplicada a foco, títulos, campos, erros, fontes, safe areas e conteúdo longo; rascunho mantido entre rotas e protegido ao recarregar. Nove testes e build/tipagem passaram; desktop e 390/320 px inspecionados sem overflow horizontal; console sem erros. JS principal ~563 kB, Lottie ~169 kB minificados; alerta Vite >500 kB permanece. Chat continua demonstração local sem API. Próximo passo: revisão visual do usuário e medição de desempenho/acessibilidade em dispositivos físicos.

## 15/12/2026 — Landing contínua

- Convertidas rotas visuais em seções de uma landing com âncoras e rolagem suave.
- Removida navegação lateral; ampliados tipografia e respiro, com cenário compartilhado e partículas atenuadas após abertura.
- Preservados marca, estados da mascote, Lottie e demonstrações; visibilidade da conversa vinculada à interseção.
- Build/tipagem e nove testes aprovados; conferência desktop/móvel e envio local. Backend preservado.

## Revisão com skills — 15/12/2026

Aplicadas web-design-guidelines e text-to-lottie por nova solicitação do usuário. Corrigidos reinícios desnecessários da aura em setView/setPaused: alterações de visibilidade/pausa preservam o segmento; mudança de pose continua selecionando o segmento correto. Removido scrollIntoView redundante com a navegação nativa; foco dos títulos preservado. Hierarquia h1 → h2 → h3, margens para foco sob o cabeçalho fixo, lazy loading abaixo da abertura e marca protegida de tradução automática.

JSONs existentes preservados e idênticos aos do player oficial local; portal conferido no frame 90 e aura nos frames 30/90/150/210 em Skia/Skottie. Integração verificada: overlays carregados, digitação curiosa, pausa funcional, console sem erros. Build/tipagem e nove testes passaram. Sem backend, nova dependência ou nova animação. Alerta de bundle >500 kB e medição física continuam pendentes.

## 16/12/2026 — Direção pessoal do front-end

- Registrado esclarecimento do usuário: experiência cinematográfica, interativa e visualmente diferente para uso pessoal, sem objetivo de venda.
- Atualizados requisito, briefing e continuidade; nenhuma mudança de código, dependência ou interface.

## 16/12/2026 — Laço e pata em metal líquido

- Integrado Paper Shaders 0.0.84 sem React, com carregamento separado e SVG local como máscara.
- Símbolo decorativo acima do título, composição responsiva, pausa e fallback estático.
- Build/tipagem e nove testes passaram; renderização e pausa/retomada conferidas no Safari desktop. Verificação móvel física pendente.

## 16/12/2026 — Abertura pessoal e modos interativos

- Regra de gosto aprovada em DESIGN.md, referenciada em AGENTS.md.
- Bebel central, texto pessoal menor, conversa acessível e menos decorações/partículas.
- Metal responde ao ponteiro; modos alteram atmosfera, reflexos e mensagem.
- Nova transição Lottie transparente validada no Skottie em frames 0/30/59.
- Build/tipagem e nove testes passaram; revisão desktop/móvel no Safari. Desempenho físico pendente.

## 16/12/2026 — Companion Mode

- Experiência pessoal sem rolagem comercial, Bebel central e camadas independentes.
- Tokens oficiais, fontes locais, ambiente CSS, modos, dock e painéis.
- Cliente /messages com proxy local, respostas reais, offline e falhas explícitos, interrupção e histórico efêmero.
- Módulos futuros identificados; nenhuma ação externa ou integração inexistente simulada.
- Build/tipagem, 13 testes, inspeção Browser desktop/móvel e screenshots. Sem dependências novas.

## 16/12/2026 — Partículas e gráficos reativos

- Campo canvas com 1.500/480 partículas, profundidade, repulsão e rastro do mouse.
- Quatro gráficos oficiais com flutuação/parallax, ondas ambientais e órbitas animadas.
- Pausa, movimento reduzido, suspensão em aba oculta e atenuação em Foco/Chat.
- Build, tipagem e 13 testes aprovados; screenshots e validação desktop/móvel, sem novas dependências.

## Ajuste do seletor — 16/12/2026

Seletor de modos reposicionado acima do mascote, vidro translúcido com blur e realces; ajustes responsivos e fallback opaco sem backdrop-filter. Build e inspeção desktop/móvel aprovados.


## Preparação para GitHub público — 16/12/2026

README refeito com capturas locais desktop/móvel, instalação, configuração, limites reais e orientação de segurança. Criado docs/PUBLISHING.md. Exclusões ampliadas para materiais pessoais, ZIPs, credenciais e arquivos locais; img_marca permite somente vetores da identidade e LOGO.md. Nenhum arquivo pessoal foi apagado. Publicação solicitada como bebel-assistance público; proteção dos e-mails do histórico autorizada com backup local. Envio remoto ainda pendente nesta entrada.


### Verificação local da publicação — 16/12/2026

142 testes Python e 13 testes frontend aprovados; build, pip check e links locais do README válidos. Varredura por padrões comuns de segredos nos 56 blobs históricos de main e nos 124 arquivos candidatos sem ocorrências; seleção aproximadamente 2,9 MB. E-mails dos cinco commits de main protegidos por regravação autorizada, com árvores/mensagens preservadas e backup privado em data/private-backups/. Referências internas do editor podem conter materiais pessoais: publicar somente main, nunca --all/--mirror. Não se trata de auditoria completa de vulnerabilidades. Publicação remota pendente: sem gh instalado e acesso ao Safari não autorizado; não há repositório remoto configurado.
