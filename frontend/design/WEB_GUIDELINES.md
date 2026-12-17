# Revisão — 15/12/2026

Escopo: frontend/src/main.ts, style.css, brand-motion.ts, scene.ts e index.html. Diretrizes locais web-design-guidelines, snapshot 434b7f9. Registro de correções e pendências; não substitui auditoria com tecnologias assistivas.

## frontend/src/main.ts

- frontend/src/main.ts:43 — título principal, conteúdo introdutório e CTA reorganizados; imagens oficiais preservadas.
- frontend/src/main.ts:50 — h1 por tela e h2 por cartão; navegação semântica com rota por hash.
- frontend/src/main.ts:56 — rótulo visível, name/autocomplete, exemplo, erro inline e botão de envio com nome acessível.
- frontend/src/main.ts:78 — skip link direciona foco ao título visível.
- frontend/src/main.ts:157 — estado textual acessível acompanha a pose; controles desabilitados somente durante preparação.
- frontend/src/main.ts:178 — rascunho protegido em recarga/fechamento e mantido entre rotas.

## frontend/src/style.css

- frontend/src/style.css:40 — foco visível e margem para títulos/campo.
- frontend/src/style.css:50 — safe areas na abertura e controles.
- frontend/src/style.css:179 — texto longo quebra sem ampliar conversa; filhos podem encolher.
- frontend/src/style.css:185 — foco composto do compositor; texto de entrada 16 px.
- frontend/src/style.css:325 — mascote móvel sticky; foco do campo conferido sem cobertura a 390 px.
- frontend/src/style.css:378 — movimento reduzido; pausa manual também interrompe loops.

## frontend/src/brand-motion.ts

- frontend/src/brand-motion.ts:13 — rota/aba/pausa coordenam loops; conteúdo semântico independente.
- frontend/src/brand-motion.ts:29 — player em import dinâmico; falha decorativa explícita, sem bloquear página.

## frontend/src/scene.ts

- Leitura do retângulo permanece no resize; ponteiro usa dimensões armazenadas.
- Pendente: medir FPS, memória e bateria em hardware físico com 3.000/8.000 partículas.

## frontend/index.html

- viewport-fit=cover, fontes críticas locais pré-carregadas e theme-color igual ao fundo.

## Pendências de validação

- Pacote principal ~563 kB minificado: aviso Vite >500 kB. Player separado ~169 kB, ~47 kB gzip.
- Leitor de tela, zoom com teclado virtual e preferência real de movimento reduzido precisam de validação em dispositivo físico.
- Navegador nesta rodada: desktop, 390×844 e 320×568 sem overflow horizontal, console sem erros; carregamento SVG, digitação/preparação/resposta e campo vazio conferidos.

Verificação adicional: pausa manual refletida na interface e preservada ao navegar; rascunho de 959 caracteres mantido ao sair para preferências e voltar. Campo limpo após o teste.

## Landing contínua — verificação de 15/12/2026

Um main, título principal h1 e seções h2; âncoras nativas, foco explícito, pausa e movimento reduzido. Animações por scroll são aprimoramento progressivo. Canvas único e menor intensidade atrás da leitura. Conferidos 1280 × 800, móvel ~390 px e largura 320 px sem overflow; envio local funcional e console sem erros. Desempenho físico e avaliação completa de leitor de tela pendentes. Nenhuma skill aplicada após a orientação do usuário para não utilizá-las.

## Revisão com skills — 15/12/2026

Aplicadas web-design-guidelines e text-to-lottie por nova solicitação do usuário. Corrigidos reinícios desnecessários da aura em setView/setPaused: alterações de visibilidade/pausa preservam o segmento; mudança de pose continua selecionando o segmento correto. Removido scrollIntoView redundante com a navegação nativa; foco dos títulos preservado. Hierarquia h1 → h2 → h3, margens para foco sob o cabeçalho fixo, lazy loading abaixo da abertura e marca protegida de tradução automática.

JSONs existentes preservados e idênticos aos do player oficial local; portal conferido no frame 90 e aura nos frames 30/90/150/210 em Skia/Skottie. Integração verificada: overlays carregados, digitação curiosa, pausa funcional, console sem erros. Build/tipagem e nove testes passaram. Sem backend, nova dependência ou nova animação. Alerta de bundle >500 kB e medição física continuam pendentes.

Achados corrigidos:
- frontend/src/main.ts: títulos internos passaram a h3; imagens abaixo da abertura usam lazy loading; navegação nativa sem segunda rolagem.
- frontend/src/style.css: margem de foco considera cabeçalho fixo.
- frontend/src/brand-motion.ts: visibilidade e pausa não reiniciam o segmento.

## Revisão da abertura — 16/12/2026

Escopo: main.ts, style.css, scene.ts, liquid-symbol.ts e brand-motion.ts. Snapshot local relido.

- frontend/src/main.ts:44 — texto pessoal, navegação por âncora e mensagem de modo com aria-live polite.
- frontend/src/main.ts:45 — controles nativos com aria-pressed e nomes visíveis; transição decorativa escondida de tecnologias assistivas.
- frontend/src/liquid-symbol.ts:12 — ponteiro sem medição de layout por evento; ignorado em pausa/toque/aba oculta/fora da abertura.
- frontend/src/brand-motion.ts:18 — transição sem loop pausa por visibilidade e controle de movimento.
- frontend/src/style.css:463 — composição com respiro e alternativas 390×844/320×568; altura mínima antiga removida para respeitar viewport pequeno.

Pendências:

- frontend/src/main.ts:126 — modo visual não tem deep link próprio; escolha é temporária nesta prévia.
- frontend/src/scene.ts:15 — medir FPS/bateria em dispositivo físico; contagem inicial agora 1.800/4.200.
- Verificação manual completa de leitor de tela e preferência real de movimento reduzido ainda pendentes. Build/tipagem e nove testes passaram; console não foi inspecionado nesta rodada.
