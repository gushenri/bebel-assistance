# Companion Mode — entrega de 16/12/2026

## Direção adotada

Emotional Futurism: Bebel oficial no centro, obsidiana, luz rosa, órbitas cromadas discretas e espaço negativo. O guia em img_marca foi inspecionado; mantidos SVGs oficiais já adotados e derivados WebP dos mascotes, inclusive laços ciano existentes. Não redesenhamos a personagem nem o logo. Paleta e fontes oficiais locais preservadas.

A composição substitui as seções com rolagem por cinco responsabilidades: ambiente, personagem, painéis, comunicação e sistema. A proposta foi materializada diretamente em HTML/CSS funcional e refinada após inspeção no navegador.

Referências: Active Theory (https://activetheory.net/) e Locomotive (https://locomotive.ca/en) consultadas; extração textual de Active Theory exige JavaScript, portanto não alegamos auditoria visual completa dessas referências. Princípios conceituais solicitados de visionOS (profundidade e revelação contextual), Apple Intelligence (feedback discreto), Detroit (estados legíveis) e Stray (companhia no ambiente) orientam a interpretação, sem reprodução de telas.

## Skills e ferramentas

Aplicadas: design, design-system, animate e plugin-management (catálogo). Browser/CUA com locators Playwright e screenshots utilizado para validar. Figma e imagegen disponíveis, sem necessidade de criar arquivos ou imagens adicionais. openai-docs disponível, dispensada porque preservamos o contrato Python sem mudar a integração OpenAI.

Não instaladas com os nomes pedidos: Build Web Apps, frontend-app-builder, frontend-testing-debugging, react-best-practices e shadcn-best-practices. A consulta ao catálogo não confirmou correspondência oficial exata para cada uma; não atribuímos plugins inventados. OpenAI Developers apareceu como disponível, não instalado. Instalações opcionais pelo diretório oficial https://chatgpt.com/plugins; nenhuma necessária para concluir este incremento local.

## Movimento e desempenho

Estado: alteração imediata ligada a eventos reais. Respiração e partículas em CSS transform/opacity, pausáveis, sem animação de command palette/atalhos. Movimento reduzido remove loops; não há WebGL no bundle ativo. Build principal ~19,4 kB JS e ~14,6 kB CSS minificados (medidas aproximadas; ver saída do build). As imagens de poses e fontes ainda representam a maior parte dos bytes. Sem medição em celular físico.

## Validação observada

- Tipagem e build Vite aprovados, sem aviso de chunk grande.
- 13 testes: 9 legados da demonstração preservada + 4 novos de estado e contrato HTTP. Novos testes usam stripTypeScriptTypes do Node 24, que emite aviso experimental.
- Browser em 1440×900, 390×844 e 320×568; inspeção visual e correção de sobreposição móvel. 320×568 com scrollWidth 320 e scrollHeight 568.
- Envio navegador → proxy Vite → FastAPI offline retornou confirmação real e estado IA desconectada, sem modelo acionado.
- Command palette com filtro Memória, painel indisponível, fechar, Foco, iluminação manual e pausa verificados.
- Console sem erros/warnings nas verificações. Contraste, foco visível e rótulos considerados; sem auditoria formal com leitor de tela.
- Screenshots desktop e móvel em screenshots/. Sem inferência real ou teste Google nesta etapa. Abort/timeout tratados em código; sem execução longa real para validar cancelamento do servidor.

Arquivos ativos: src/main.ts, src/style.css, src/companion-state.ts, src/agent-client.ts, vite.config.js; testes em tests/agent-client.test.mjs e tests/companion-state.test.mjs. Documentação atualizada na raiz e frontend/README.md. Backend e assets originais não alterados nesta etapa.

Verificação final adicional: Chat Mode permite enviar mantendo o painel aberto; com API encerrada, o navegador mostrou falha explícita no histórico e no estado da Bebel. API temporária encerrada ao final. Prévia Vite existente preservada na porta 5173. Build final: JS 19,53 kB, CSS 14,94 kB minificados.

## Revisão de movimento — 16/12/2026

A pedido do usuário, campo ampliado para 1.500 partículas desktop/480 móvel em canvas 2D, mouse tracker com rastro/repulsão, gráficos chrome/orbit/ribbon/crystal existentes com parallax e flutuação. Ondas e órbitas complementam profundidade. Cursor nativo preservado; tracker desativado em controles, toque, redução de movimento e pausa. Foco/Chat reduzem densidade. Mola 100/10; CSS transform/opacity nos loops. JS final 23,83 kB minificado/9,47 kB gzip; CSS 17,36 kB. Quatro WebPs somam ~209 kB adicionais. Sem dependências novas. Build/tipagem e 13 testes passaram. Browser verificou pointer transforms, pausa, Foco, desktop e móvel 390×844 sem overflow ou erros observados. Capturas ambient-desktop.jpg e ambient-mobile.jpg. FPS/bateria não medidos; redução de movimento implementada, sem emulação do sistema nesta rodada.
