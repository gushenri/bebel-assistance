# Progresso

Atualizado em 15/12/2026, referência America/Sao_Paulo.

## Estado atual

- Fases 0 a 2 implementadas: documentação, ambiente Python 3.13, Git, saúde e entrada de mensagens.
- Fase 3: integração OpenAI preparada e testada por simulação; opção Ollama local implementada e exercitada. IA desligada por padrão; OpenAI não foi acionada. Modelo/orçamento pagos não definidos.
- Qwen3 4B Instruct 2507 Q4_K_M instalado e avaliado no MacBook Air M4/16 GiB com Ollama 0.40.14. Tag explícita qwen3:4b-instruct-2507-q4_K_M, download aproximadamente 2,5 GB, checksum verificado pelo Ollama. Variante Thinking anterior preservada.
- Rota /messages aceita provedor ollama por configuração explícita do servidor. Modelo/endpoint locais fixados, contexto 4096, saída 256 por padrão, prazo 20 segundos, sem retentativas ou fallback para nuvem. Ferramenta fictícia opcional disponível conforme abaixo.
- Conversa experimental: os três casos concluíram sem thinking separado ou truncamento. Filtro original errou ([1,2]); condição explícita acertou ([1]). Não apresentar como confiabilidade geral aprovada.
- Rodada explícita: 3,511 s / 0,703 s / 2,022 s; o primeiro pedido inclui carregamento. Relatórios preservados em reports/ollama-qwen3-instruct*.json.
- Verificação real da rota com modelo local: HTTP 200 em 1,265 s, resposta correta sobre ausência de capacidade de enviar e-mail. Evidência em reports/ollama-route-smoke.json.
- 58 testes passaram na integração anterior; pip check e git diff --check sem erros. HTTPX2 já instalado passou a dependência direta; nenhuma instalação adicional de biblioteca.
- Modelo descarregado (/api/ps vazio) e servidor temporário encerrado ao concluir. Sem serviço de login. Modelo disponível no disco.
- Usar .venv/bin/python (Python 3.13) para Bebel; Homebrew mudou o python3 global na sessão anterior.
- Nenhuma chave real, compra, envio de e-mail, chamada OpenAI, memória persistente ou execução de ferramenta externa foi realizada.

## Investigação anterior concluída

A tag curta qwen3:4b instalada aponta para Qwen3-4B-Thinking-2507, somente thinking. Metadados locais e ficha oficial confirmam a causa de think=false não desativar o raciocínio. Dois testes limitados truncaram inclusive com bloco manualmente fechado. Evidências em reports/OLLAMA_TEST.md e reports/ollama-qwen3-thinking-diagnostic.json.

## Incremento atual — ferramentas fictícias

- listar_tarefas registrada explicitamente em backend/app/tools/tasks.py; dados fictícios imutáveis, somente leitura e filtros categoria E status validados com Pydantic estrito, campos extras proibidos.
- BEBEL_TOOLS_ENABLED=false por padrão; ativação apenas com Ollama. OpenAI+ferramentas retorna 503 antes de chamar provedor.
- Até duas chamadas ao modelo e uma consulta por requisição; prazo global compartilhado e saída limitada por chamada. Chamadas desconhecidas, argumentos inválidos, lotes, repetição e falhas são rejeitados, sem retries.
- Resultado devolvido ao modelo em mensagem tool. Logs incluem run_id, status, duração, nome fixo da ferramenta e uso somado, sem conteúdo ou argumentos.
- Avaliação real em reports/ollama-task-tools.json: acadêmicas pendentes retornou apenas ID 1/título correto em 4,422 s; profissionais pendentes retornou conjunto vazio em 2,572 s. Ambos executaram listar_tarefas. Texto final ainda exige conferência.
- Modelo descarregado e servidor temporário encerrado; nenhum download, biblioteca nova, conta externa ou escrita em dados reais.

## Incremento atual — consultar_eventos simulada

- Decisão do usuário: antecipar Google Calendar somente leitura. Esta primeira etapa usa somente dados simulados, sem OAuth ou acesso Google.
- Ferramenta em backend/app/tools/events.py; registro explícito compartilhado em tools/registry.py. Mantida listar_tarefas e seus testes.
- Argumentos: data_inicio inclusiva e data_fim exclusiva (YYYY-MM-DD), 1–31 dias, fuso IANA opcional America/Sao_Paulo. Campos extras/tipos inválidos são bloqueados antes da execução.
- Agenda fixa em 10, 11 e 17/12/2026. Sobreposição considera eventos noturnos, dia inteiro e ocorrências recorrentes previamente expandidas. Horários convertidos, comparações em UTC. Sem expansão RRULE.
- Ativação e limites existentes preservados: BEBEL_TOOLS_ENABLED, somente Ollama, uma ferramenta total e duas inferências no máximo, prazo global. Logs registram apenas nome permitido, sem datas ou eventos.
- 45 testes direcionados de eventos/tarefas passaram. Testes do ciclo com provedor simulado; não houve inferência real nesta etapa. Seleção de datas/ferramenta pelo modelo e texto final ainda exigem avaliação.
- Nenhuma dependência, conta, token, serviço iniciado, download, escrita de evento ou chamada externa adicionada.

## Incremento atual — referência temporal e avaliação da agenda

- Implementados hoje/amanha/esta_semana como periodo de consultar_eventos, sem misturar datas explícitas. O código calcula o intervalo no fuso solicitado com referência UTC única por mensagem; fuso padrão America/Sao_Paulo. Semana de segunda inclusiva à segunda seguinte exclusiva, incluindo dias já passados; hoje é o dia completo.
- O relógio real é usado em produção; apenas os testes e a avaliação substituem a função now_utc. O modelo recebe o contexto temporal e solicita período, sem precisar calcular datas relativas.
- 18 testes novos cobrem referência perto de meia-noite, virada do ano, ano bissexto, domingo/segunda, horário de verão e rejeição de argumentos misturados/inválidos.
- Cinco perguntas explícitas avaliadas antes da mudança: ferramenta e intervalos corretos, com ressalva na apresentação de dia inteiro/UTC. Primeira rodada após a mudança acertou os três períodos relativos, mas falhou em dois casos explícitos; evidências preservadas em reports/calendar-baseline.json e calendar-relative-first.json.
- Ajustadas instruções de concisão, fim inclusivo e apresentação de dia inteiro; rodada final em reports/calendar-relative.json. Avaliação de resposta textual é manual, separada da verificação automática de ferramenta/intervalo.

## Próximo passo

OAuth Google Calendar concluído e consulta real de hoje validada em 15/12/2026. Próximo incremento: verificar o fluxo completo de pergunta → Ollama → Google → apresentação, conferindo o intervalo solicitado. Não usar scripts de captura de avaliação com dados reais. Histórico, banco de tarefas e edição continuam adiados.

## Uso

Consultar README para iniciar Ollama e API manualmente com BEBEL_AI_ENABLED=true e BEBEL_AI_PROVIDER=ollama. Sem essas configurações, o modo offline permanece. Avaliação independente: .venv/bin/python scripts/evaluate_local_instruct.py. Respostas ainda exigem conferência; não há histórico entre mensagens.

Para consultar tarefas: ativar também BEBEL_TOOLS_ENABLED=true. Repetir avaliação com scripts/evaluate_task_tools.py.

Verificação final do incremento: 76 testes passaram (18 específicos de ferramentas); git diff --check sem erros.

Consultar eventos simulados usa a mesma ativação de ferramentas; exemplos e limites no README.

Verificação final da agenda simulada: 103 testes passaram, incluindo 27 novos testes de eventos; git diff --check sem erros.

Resultado final dos passos 1 e 2: 121 testes passaram; avaliação real com 7/8 intervalos corretos e 3/3 períodos relativos resolvidos pelo código. Permanecem erro de fim inclusivo e ressalvas textuais em eventos noturnos/dia inteiro. Evidências e revisão manual em reports/CALENDAR_EVALUATION.md e calendar-*.json. Modelo descarregado e servidor temporário encerrado. Antes de confiar na agenda real, priorizar essas correções; OAuth não foi implementado.

## Estrutura do front-end — 10/12/2026

Criada `frontend/` na raiz, ao lado de `backend/`, com README de finalidade e estado. Apenas organização inicial solicitada pelo usuário; interface, stack e integração com a API ainda não implementadas.

## Agenda corrigida e Google preparado — 15/12/2026

- Fim inclusivo explícito resolvido por Python; modo exclusivo legado preservado e combinações conflitantes rejeitadas. Limite de 31 dias mantido.
- Resposta de agenda montada pelo código, sem segunda inferência: datas/offsets completos em eventos noturnos e fuso da agenda em dia inteiro. Títulos reais não voltam ao modelo. Seleção semântica do período continua dependente do modelo.
- Avaliação real do Ollama: 8/8 intervalos e 3/3 períodos relativos corretos. Revisão textual coerente nos oito casos; primeira chamada 9,269 s, demais 0,908–2,365 s. Evidência em reports/calendar-relative-deterministic.json, sem substituir relatórios anteriores.
- Adaptador REST Google Calendar primary somente leitura, ativado exclusivamente por BEBEL_CALENDAR_SOURCE=google; padrão simulated. Campos mínimos, recorrências expandidas pelo Google, limite de três páginas de 100 eventos, sem resultados parciais/fallback/retries.
- CLI scripts/connect_google_calendar.py implementa OAuth desktop com PKCE/state/loopback, renovação e revogação. Credenciais/tokens em data/google, arquivos 600/diretório 700 e gravação atômica. Texto claro protegido por permissões; sem Keychain/criptografia própria. Diretório preparado, JSON do usuário ainda ausente na última verificação.
- 142 testes passaram, pip check e git diff --check sem erros. Testes Google usam transporte simulado. Sem dependências novas, conta conectada, eventos reais consultados, credenciais exibidas ou mutações de eventos.
- Modelo descarregado (/api/ps vazio) e servidor temporário encerrado após avaliação. Timeout global da rota não encerra imediatamente a thread de HTTP Google; timeout por operação de 4 s, páginas limitadas e sem retries.

## Preparação visual do front-end — 15/12/2026

Solicitado site cinematográfico com ponteiro interativo e Three.js. Inspecionados guia e oito PNGs em img_marca; inventário, problemas de recorte, divergência de laços, estados e checklist em frontend/DESIGN_BRIEF.md. Próximo passo do front-end: definir apresentação versus painel, referências e comportamento do ponteiro para criar protótipo. Stack e interface não implementadas; OAuth continua pendente de forma independente.

## Estudos de logo — 15/12/2026

Decisão do usuário: marca escrita `bebel.`, sem “Assistance”, com símbolo “b” personalizado, rosa e referência sutil à mascote. Quatro conceitos visuais gerados por image_gen em `img_marca/estudos/bebel-logo-opcoes-v1.png`: orelha externa, laço em negativo, traço contínuo e orelha interna. São propostas para comparação; nenhuma opção aprovada ou vetorizada. Próximo passo visual: escolher e refinar uma direção.

## Revisão do logo — 15/12/2026

Usuário rejeitou as quatro opções de “b” e solicitou laço mais pata. Nova prancha em `img_marca/estudos/bebel-laco-pata-opcoes-v2.png`, com quatro composições, mantendo `bebel.` sem “Assistance”. Seleção e vetorização pendentes; esta direção substitui a exploração do monograma como próximo passo.

## Direção escolhida para a marca — 15/12/2026

Usuário escolheu a opção 01 de laço com pata e explicou o tributo à sua cachorrinha Bebel, que faleceu. Laço com leitura de infinito e pata central é a direção adotada. Refinamento horizontal ao lado de `bebel.` em `img_marca/estudos/bebel-laco-infinito-horizontal-v3.png`; esta nova composição ainda aguarda avaliação. Não há vetor final.

## Logo vetorial — 15/12/2026

A pedido do usuário, desenhados quatro SVGs transparentes diretamente em `img_marca`: assinaturas para fundos claro/escuro e símbolos rosa/marfim. Laço infinito, pata e letras são curvas próprias, sem fontes ou PNG embutidos. Reconstrução vetorial baseada na direção escolhida, com ajuste manual das letras, não traçado idêntico ao raster. XML e estrutura dos quatro arquivos validados; renderização da assinatura clara conferida via Quick Look. Entrega vetorial disponível para revisão visual.

## Conexão Google confirmada — 15/12/2026

Após o usuário adicionar sua conta como testador, OAuth foi reiniciado e concluído com sucesso no navegador. Consulta real de hoje via registro de ferramentas com BEBEL_CALENDAR_SOURCE=google passou. Nenhum título, horário, ID ou quantidade de eventos foi exibido ou salvo em relatórios. Tokens permanecem no armazenamento privado ignorado pelo Git. Validação direta do adaptador; fluxo completo com Ollama ainda não reavaliado com a conta real. Nenhum evento alterado e nenhum servidor permanente iniciado. Fonte padrão continua simulated; Google requer configuração explícita ao iniciar a API.

## Referências do front-end — 15/12/2026

Referências visuais recebidas: Active Theory (principal), AST & Partners e Daniel Aristizabal. Confirmados laços ciano, cores do guia e abertura cinematográfica com acesso ao painel; Bebel, cenário e partículas reagem suavemente ao ponteiro. Briefing atualizado, sem implementação de interface.

## Protótipo cinematográfico — 15/12/2026

Abertura implementada em frontend/ com TypeScript, Vite e Three.js: mascote oficial, logo existente, halo, partículas com repulsão ao ponteiro e mola amortecida para parallax. Layout móvel, pausa, movimento reduzido, fallback sem WebGL e suspensão fora da cena/aba. #painel abre prévia explicitamente identificada, sem API. Build e tipagem passaram; inspeção desktop/móvel, pausa e navegação realizadas. Dependências npm com lock; auditoria de instalação reportou zero vulnerabilidades. Servidor de desenvolvimento local em 127.0.0.1:5173 para revisão. Imagem ~2,23 MB e JS ~542 kB minificado geram pendência de otimização. Próximo passo visual: avaliar composição e intensidade de movimento com o usuário; depois integrar painel em incremento próprio.

## Refinamento cinematográfico — 15/12/2026

Refinada abertura existente: arcos 3D iluminados, névoa procedural, chão em perspectiva, aproximação inicial da câmera e poeira/bokeh em três faixas de profundidade. Partículas agora com repulsão ampliada, arrasto, componente tangencial e brilho reativo. 650 partículas em carregamento estreito/1.800 nos demais. Sem dependências novas. Build/tipagem passaram; console sem erros, pausa, painel e breakpoint 390 × 844 conferidos, sem overflow horizontal. Próximo passo: revisão visual pelo usuário e medição em dispositivos físicos antes de ampliar efeitos. JS ~552 kB minificado; otimização segue pendente.

## Abertura imersiva contínua — 15/12/2026

Correção após revisão do usuário: abertura agora em uma única tela 100svh, sem seção inferior/rodapé na entrada. Campo de partículas distribuído por todo o enquadramento, sem concentração central; origens projetadas por profundidade e recalculadas ao redimensionar. 1.700 pontos em carregamento estreito e 4.200 nos demais; arcos atenuados e chão marcado removido. Build/tipagem passaram. Inspeção 1280 × 720 e 390 × 844 confirmou altura da página igual à tela; pausa e painel funcionam, console sem erros. FPS físico ainda não medido.

## Redesign com novos gráficos e Figma — 15/12/2026

Site redesenhado com os novos gráficos de img_marca. Arquivo Figma criado na equipe Zela escolhida pelo usuário: https://www.figma.com/design/RexMqukx9I0zNK1RTQurL4, com abertura desktop/móvel e painel em camadas editáveis; imagens, fontes e composição inspecionadas. Abertura central com objetos holográficos/cromados e modos presença/afeto/descanso. Painel demonstrativo com navegação, tarefas fictícias, conversa fixa local e preferências. Assets WebP derivados preservando originais; Bebel ~198 kB, fontes do guia hospedadas localmente com OFL. Sem dependências novas ou backend acionado. Build/tipagem e git diff --check passaram; testes de navegador cobriram 390 × 844, 320 × 568, pausa, poses, navegação, tarefas e texto literal no chat. Detalhes em frontend/design/README.md. Próximo passo visual: revisão pelo usuário e medições no celular físico; integração da interface com API segue separada.

## Mascote na conversa e universo ampliado — 15/12/2026

Implementada mascote na conversa: sleeping ao entrar/ficar ociosa, curious ao digitar, pose atenta durante 900 ms de preparação demonstrativa e happy por 2,4 s após resposta. Inatividade de digitação de 4,5 s e blur devolvem ao descanso. Estado tipado em frontend/src/conversation-state.ts, sem reiniciar animação por tecla; prioridades e timers cancelados/invalidados ao sair ou descartar. Chat permanece demonstração local, sem API. Partículas agora também no fundo da conversa: canvas único, 3.000/8.000 pontos no carregamento estreito/desktop, repulsão/arrasto/brilho reforçados. Cinco gráficos adicionais extraídos para WebP; curiosa/atenta também otimizadas. Figma não usado. animate-expo consultada e adaptada via animate; Pets restrito ao ChatGPT, sem operações sobre pets. Nove testes de estado e build/tipagem passaram; navegação/cancelamento/pausa e layouts 390/320 conferidos no navegador, console sem erros. Próximo passo: revisão do usuário e medição de FPS/teclado em celular físico; integração real da conversa continua separada.

## Redesign com Web Design Guidelines e Lottie — 15/12/2026

Implementado novo layout para abertura, painel, conversa e preferências, preservando mascote oficial/laços ciano, paleta, partículas imersivas e estados existentes. Skill text-to-lottie de diffusionstudio/lottie instalada; dois overlays autorais locais (portal e aura por estado) validados no player oficial Skia/Skottie e integrados via lottie-web/SVG em chunk separado. Figma não usado. Revisão web-design-guidelines aplicada a foco, títulos, campos, erros, fontes, safe areas e conteúdo longo; rascunho mantido entre rotas e protegido ao recarregar. Nove testes e build/tipagem passaram; desktop e 390/320 px inspecionados sem overflow horizontal; console sem erros. JS principal ~563 kB, Lottie ~169 kB minificados; alerta Vite >500 kB permanece. Chat continua demonstração local sem API. Próximo passo: revisão visual do usuário e medição de desempenho/acessibilidade em dispositivos físicos.

## Landing page contínua — 15/12/2026

Convertidas as telas em seções de um único main: abertura, apresentação do dia, conversa e preferências. Navegação por âncoras com rolagem suave; removida barra lateral. Universo Three.js fixo acompanha toda a página com intensidade reduzida progressivamente após a abertura. Entradas sutis por scroll em navegadores compatíveis, com alternativa estática e respeito à pausa/movimento reduzido. Portal e aura existentes preservados; visibilidade por interseção controla Lottie e ciclo da conversa. Sem alterações no backend, dependências ou assets originais. Após orientação do usuário, trabalho continuou sem skills; apenas leitura inicial ocorreu antes dessa orientação.

Build/tipagem e nove testes passaram. Navegador conferido em desktop 1280 × 800 e móvel ~390 px; largura 320 px sem overflow horizontal, envio demonstrativo com resposta e console sem erros. Alerta de chunk principal >500 kB permanece. Próximo passo: revisão visual do fluxo contínuo e medição em aparelho físico. Conversa continua local, sem IA.

## Revisão com skills — 15/12/2026

Aplicadas web-design-guidelines e text-to-lottie por nova solicitação do usuário. Corrigidos reinícios desnecessários da aura em setView/setPaused: alterações de visibilidade/pausa preservam o segmento; mudança de pose continua selecionando o segmento correto. Removido scrollIntoView redundante com a navegação nativa; foco dos títulos preservado. Hierarquia h1 → h2 → h3, margens para foco sob o cabeçalho fixo, lazy loading abaixo da abertura e marca protegida de tradução automática.

JSONs existentes preservados e idênticos aos do player oficial local; portal conferido no frame 90 e aura nos frames 30/90/150/210 em Skia/Skottie. Integração verificada: overlays carregados, digitação curiosa, pausa funcional, console sem erros. Build/tipagem e nove testes passaram. Sem backend, nova dependência ou nova animação. Alerta de bundle >500 kB e medição física continuam pendentes.

## Direção pessoal do front-end — 16/12/2026

Usuário esclareceu que o site é pessoal, sem objetivo de venda; prioridade cinematográfica, interativa e visualmente diferente. Requisito registrado em PROJECT.md e frontend/DESIGN_BRIEF.md. Próximo incremento visual proposto: revisar composição, textos e seções existentes para priorizar cena e interação, com conversa e controles acessíveis. Interface não alterada nesta etapa; integração da API permanece separada.

## Símbolo em metal líquido — 16/12/2026

Implementado na abertura acima do título usando SVG original e @paper-design/shaders 0.0.84 fixado no lock. Stack TypeScript/Vite/Three.js preservada. Módulo liquid-symbol.ts carrega biblioteca sob demanda, processa máscara local e controla pausa/visibilidade/descarte; SVG permanece como fallback para falha de carga/WebGL. Reflexos prateados com leve tint rosa, resolução limitada a 500 mil pixels. Build/tipagem e nove testes existentes passaram; renderização, pausa e retomada conferidas no Safari desktop. Chunk decorativo ~32,8 kB minificado (~10,2 kB gzip); alerta anterior de chunk principal >500 kB continua. Nenhum backend acionado. Próximo passo: revisão visual pelo usuário e inspeção móvel/desempenho físico; estes não foram medidos nesta etapa. Prévia existente em http://127.0.0.1:5173/#inicio.

## Abertura pessoal cinematográfica — 16/12/2026

Regra aprovada via learn-taste registrada em DESIGN.md; AGENTS.md passa a exigir sua leitura antes de alterações de UI. Abertura recomposta com Bebel central, texto pessoal discreto, acesso direto à conversa e menos objetos em primeiro plano. Presença/Afeto/Descanso agora alteram pose, mensagem, atmosfera e velocidade/tint do metal. Ponteiro altera a direção dos reflexos, sem leitura de layout por movimento; toque continua usando controles convencionais. Cena reduzida de 3.000/8.000 para 1.800/4.200 partículas na seleção inicial por largura.

Nova scene-3 Lottie transparente (60 frames/30 fps, dois contornos em expansão) marca a troca de modo e termina sem resíduo. Mantidos portal e aura existentes. Validação no player oficial diffusionstudio/lottie em /private/tmp/bebel-skottie: JSON válido, /__context confirmou bebel/scene-3 e frames 0/30/59 inspecionados no Skia/Skottie. Player de autoria separado da aplicação. Instalação temporária do player reportou quatro vulnerabilidades moderadas; nenhuma dependência nova foi adicionada à Bebel nesta etapa.

Build/tipagem e nove testes existentes passaram; git diff --check limpo. Safari: composição desktop, troca Afeto/Descanso, pausa e layouts responsivos 390×844 e 320×568 inspecionados. Revisão web-design-guidelines registrada em frontend/design/WEB_GUIDELINES.md. Sem auditoria completa de leitor de tela, medição de FPS/bateria, teste físico móvel ou inspeção de console nesta rodada. Principal ~566 kB minificado, aviso >500 kB continua. API não integrada; conversa permanece demonstração. Próximo passo: revisão visual pelo usuário e medição física antes de ampliar efeitos.

## Companion Experience — 16/12/2026

Substituída landing contínua por Companion Mode funcional em viewport única: Bebel central, ambiente CSS 2.5D, dock, command palette, painéis contextuais, Foco/Ambiente/Chat e iluminação por horário/manual. Texto integrado ao contrato real /messages por proxy local; sem respostas demonstrativas no fluxo ativo. Estados tipados independentes, offline/falha/interrupção explícitos. Histórico apenas em memória da sessão, sem contexto entre requisições. Nenhum backend ou asset original modificado. Sem dependências novas; JS ativo ~19 kB minificado, efeitos Three.js/Lottie antigos preservados fora do bundle.

Build/tipagem e 13 testes passaram. Browser: desktop 1440×900, móveis 390×844 e 320×568, sem overflow em 320; envio real à API offline, paleta de comandos, iluminação, painéis, Foco e pausa verificados. Console sem erros observados; screenshots em frontend/design/screenshots. IA paga e Google não acionados. Próximo: revisar composição com usuário e ampliar contrato estruturado para fontes/resultados/autorizações antes de habilitar ações externas. Voz, anexos, memória, integrações futuras, arraste de painéis e Mini Companion pendentes. Detalhes em frontend/design/COMPANION.md.

Verificação final adicional: Chat Mode permite enviar mantendo o painel aberto; com API encerrada, o navegador mostrou falha explícita no histórico e no estado da Bebel. API temporária encerrada ao final. Prévia Vite existente preservada na porta 5173. Build final: JS 19,53 kB, CSS 14,94 kB minificados.

## Atmosfera reativa — 16/12/2026

Implementado ambient-motion.ts: canvas 2D com 1.500 partículas desktop/480 abaixo de 760 px, três profundidades, brilho, deriva, repulsão/tangente ao mouse e rastro luminoso. Parallax amortecido (mola 100/10) nos gráficos oficiais chrome/orbit/ribbon/crystal, flutuação CSS, ondas e órbitas. Sem dependências novas nem alterações de API. Foco/Chat reduzem partículas e ocultam objetos; pausa/reduced-motion/aba oculta encerram o loop; resize e HMR com descarte. Tracker somente mouse/ponteiro fino, desativado sobre controles e painéis, sem substituir cursor nativo.

Build/tipagem e 13 testes passaram; Browser desktop 1440×900 e móvel 390×844 inspecionados, reação ao ponteiro confirmada por transforms, pausa limpou transforms e Foco conferido. Sem overflow móvel, quatro assets carregados e console sem erros observados. Capturas ambient-desktop.jpg/ambient-mobile.jpg em frontend/design/screenshots. Sem medição de FPS/bateria ou aparelho físico; redução de movimento verificada no código, sem emulação de preferência do sistema nesta rodada. Próximo passo: avaliar intensidade com usuário e medir em dispositivo físico antes de aumentar densidade.

## Ajuste do seletor — 16/12/2026

Seletor Companion/Foco/Ambiente elevado e acabamento liquid glass em CSS: blur/saturação, reflexos, bordas e opção ativa translúcida. Validado em 1440×900 (~41 px de distância da imagem) e 390×844 sem sobreposição/overflow; troca Foco conferida. Build/tipagem aprovados. Capturas mode-glass-desktop.jpg e mode-glass-mobile.jpg. Sem dependências novas.


## Preparação para GitHub público — 16/12/2026

README refeito com capturas locais desktop/móvel, instalação, configuração, limites reais e orientação de segurança. Criado docs/PUBLISHING.md. Exclusões ampliadas para materiais pessoais, ZIPs, credenciais e arquivos locais; img_marca permite somente vetores da identidade e LOGO.md. Nenhum arquivo pessoal foi apagado. Publicação solicitada como bebel-assistance público; proteção dos e-mails do histórico autorizada com backup local. Envio remoto ainda pendente nesta entrada.


### Verificação local da publicação — 16/12/2026

142 testes Python e 13 testes frontend aprovados; build, pip check e links locais do README válidos. Varredura por padrões comuns de segredos nos 56 blobs históricos de main e nos 124 arquivos candidatos sem ocorrências; seleção aproximadamente 2,9 MB. E-mails dos cinco commits de main protegidos por regravação autorizada, com árvores/mensagens preservadas e backup privado em data/private-backups/. Referências internas do editor podem conter materiais pessoais: publicar somente main, nunca --all/--mirror. Não se trata de auditoria completa de vulnerabilidades. Publicação remota pendente: sem gh instalado e acesso ao Safari não autorizado; não há repositório remoto configurado.
