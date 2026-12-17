# Bebel — Companion Experience

Aplicação pessoal em viewport única, Vite + TypeScript + CSS, sem dependências novas. Fontes locais e imagens WebP derivadas dos originais oficiais; logo SVG existente preservado. Nenhum recurso gráfico novo foi gerado.

## Executar

Na raiz, iniciar a API offline:

```sh
.venv/bin/python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Em outro terminal:

```sh
cd frontend
npm ci
npm run dev
```

Abrir http://127.0.0.1:5173. `npm run build`, `npm test` e `npm run preview` verificam e servem o build. Dev e preview encaminham `/api` exclusivamente a `127.0.0.1:8000`. Hospedagem estática isolada requer proxy equivalente; não publicar sem os controles de segurança previstos na arquitetura.

Para IA real, seguir configuração explícita de Ollama ou OpenAI no README da raiz. A UI não ativa provedores, lê credenciais ou muda permissões. Google e ferramentas continuam sujeitos à configuração do servidor. Nesta entrega validamos a API offline, sem inferência paga ou consulta Google.

## Implementado

- Companion central, ambiente 2.5D CSS, partículas, órbitas e cinco camadas com tokens.
- Dock, command palette com filtro e ⌘/Ctrl+K, Escape, painéis com fechar/expandir/fixar.
- Texto via `/messages`, retorno contextual recolhível e conversa expandida. Histórico efêmero de até 20 perguntas; cada requisição continua independente no backend.
- Espera real, falha, offline e interrupção local. Abortar o fetch não garante cancelar execução já iniciada no servidor; sem retentativa automática. Prazo do cliente 45 s.
- Companion/Foco/Ambiente e Chat Mode nas configurações. Iluminação automática pelo relógio local ou manual; preferências apenas nesta sessão.
- Doze estados tipados, sem timers que simulem execução; poses existentes usadas quando adequadas. Estados de voz, execução e aprovação reservados, não acionados sem integração.
- Voz e anexos informam indisponibilidade sem solicitar microfone/arquivos. Módulos futuros exibem limites reais.

## Estrutura e dados

`main.ts` compõe as camadas, navegação e eventos. `companion-state.ts` controla estado visual sem depender da navegação. `agent-client.ts` valida a resposta HTTP; toda escolha de ferramenta, modelo, permissão e segredo fica no Python. Mensagens são renderizadas com `textContent`, sem interpretar HTML do usuário/modelo. `style.css` centraliza cores oficiais, fontes, camadas e movimento. O ambiente usa CSS para evitar carregar Three.js/Lottie/shaders na entrada; módulos antigos preservados, fora do bundle ativo.

## Pendências e limites

Voz, upload, memória persistente, histórico entre sessões, e-mails, notícias, redes, automações, resultados/fontes estruturados e aprovação vinculada a argumentos exatos precisam de contratos de backend. Nenhuma ação sensível habilitada. Mini Companion requer host desktop futuro. Não existe modelo 3D utilizável da Bebel integrado; imagens não articulam sua anatomia.

Painéis não são arrastáveis nem têm sistema de janelas múltiplas; um painel contextual por vez. Agenda e tarefas preparam perguntas, sem criar calendários ou listas fictícias. Fonte simulada/real segue o servidor e deve ser conferida na resposta; API atual retorna texto sem metadados estruturados de fontes.

Validação e screenshots: [design/COMPANION.md](design/COMPANION.md). Sem auditoria completa de acessibilidade ou medição física de bateria/FPS.

## Atmosfera reativa

`src/ambient-motion.ts` renderiza 1.500 partículas desktop/480 móvel em canvas 2D, com deriva, profundidade, repulsão e rastro do mouse. Os quatro gráficos oficiais flutuam em CSS e acompanham o ponteiro com parallax amortecido. Pausa em configurações/controle inferior; preferência de movimento reduzido respeitada. Loop suspenso em aba oculta; Foco/Chat atenuam o ambiente. Capturas atualizadas em design/screenshots/ambient-*.jpg. Sem novas dependências; FPS/bateria físicos ainda não medidos.
