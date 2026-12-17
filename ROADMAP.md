# Roadmap proposto

Plano inicial ajustável durante a construção. As fases originais são preservadas; a fase 14 consolida práticas já presentes desde o início. Cada fase será executada em pequenos incrementos, com explicações antes e durante o trabalho, sem exercícios ou avaliações obrigatórias.

| Fase | Entrega | Critério de passagem |
| --- | --- | --- |
| 0 — Fundamentos e planejamento | Conceitos, arquitetura e escopo documentados | Base documental consistente para orientar o desenvolvimento |
| 1 — Ambiente e Git | Ambiente Python isolado, dependências, Git e exclusão de segredos | Ambiente reproduzível, configuração explicada e nenhum segredo versionado |
| 2 — Python e FastAPI | API local pequena, sem LLM | Contrato e erros testados; funcionamento do endpoint explicado |
| 3 — LLMs | Texto enviado a um modelo, sem ferramentas | Configuração protegida, limites de entrada/saída, erros e consumo observáveis; orçamento acordado |
| 4 — Tool calling | Agente consulta tarefas fictícias | Testes de chamada válida, inválida, ferramenta desconhecida e limite do ciclo |
| 5 — Dados e memória | Histórico em SQLite, seleção explícita de contexto | Recuperação após reinício, isolamento de conversas e regras de retenção/exclusão; marco do MVP local |
| 6 — Gmail | OAuth e consulta de mensagens; rascunho/envio em incrementos posteriores | Escopos mínimos, revogação, conteúdo não confiável e aprovação antes de envio |
| 7 — Notícias | Fontes escolhidas e resumo com origem | Duplicatas, falha de fonte, data e atribuição verificadas |
| 8 — Automações | Agendamentos persistentes | Fuso horário, reinício, retentativas e idempotência definidos e testados |
| 9 — Dashboard e PWA | Interface e central de aprovações | Autenticação antes de acesso remoto; fluxo testado em iPhone/MacBook; limitações de offline explícitas |
| 10 — Notificações | Alertas configuráveis | Permissão, entrega, deduplicação e preferências testadas em dispositivos-alvo |
| 11 — Agenda e produtividade | Eventos e tarefas reais | Fuso, conflitos e aprovação de alterações cobertos |
| 12 — Instagram e LinkedIn | Integrações oficiais viáveis | Permissões e termos atuais verificados; nenhuma promessa de endpoint sem validação; publicação aprovada |
| 13 — Siri e voz | Entrada/saída de voz e integração viável com Siri | Privacidade, falha de transcrição e confirmação de ações testadas |
| 14 — Consolidação de qualidade | Revisão de segurança, testes, avaliações do agente e observabilidade | Cenários adversariais, custos, recuperação e políticas de dados revisados |
| 15 — Nuvem | Implantação com infraestrutura escolhida por necessidade | HTTPS, segredos, orçamento, backup restaurável, monitoramento e rollback verificados |

## Estado dos primeiros marcos

- Fase 0: base documental organizada; formato ajustado para implementação com explicações.
- Fase 1: ambiente virtual e configuração Python preparados; Git inicializado localmente.
- Fase 2: base HTTP entregue com saúde, entrada de mensagem, validação e testes de sucesso e erro, sem LLM.
- Fase 3 em andamento: integração segura de texto preparada e testada por simulação, desativada por padrão.
- Experimento local realizado: Ollama + Qwen3 4B no M4/16 GiB, dois casos completos e um truncado. Integração local à Bebel ainda pendente.
- Próximo marco: ajustar ou comparar modelo local antes de conectar /messages. OpenAI permanece desativada; orçamento/chave só são necessários se retomarmos o provedor pago.

## Ajustes recomendados ao plano original

- Definir o MVP local como as fases 1 a 5, antes de conectar contas.
- Introduzir testes e segurança em cada fase, com aprofundamento na 14.
- Adiar PostgreSQL até existir necessidade; estudar SQL e persistência primeiro em SQLite.
- Avaliar Docker, n8n, AWS e frameworks somente no marco que resolverem um problema real.
- Recursos de escrita em serviços externos vêm depois da leitura e de uma política de aprovação testada.

## Definição de incremento concluído

O incremento foi implementado e explicado, o comportamento foi verificado, falhas relevantes foram tratadas, decisões estão documentadas e o próximo passo está delimitado. Não há avaliação de compreensão como condição para avançar.

## Investigação local — 10/12/2026

Causa do raciocínio persistente identificada: qwen3:4b instalado é Thinking-2507, somente thinking. Dois testes limitados confirmaram truncamento mesmo com think=false ou bloco fechado. Próximo incremento proposto: avaliar variante de resposta direta; fase 3 e integração local continuam pendentes.

## Integração local experimental — 10/12/2026

- Avaliada variante Qwen3 4B Instruct 2507 Q4_K_M: resposta direta e sem truncamento nos três casos; erro semântico no filtro original, acerto com condição explícita.
- Implementada opção Ollama em /messages, desligada por padrão, sem ferramentas, com limites e falhas sanitizadas.
- Fase 3 possui caminho local funcional experimental; confiabilidade geral ainda não aprovada. OpenAI não foi acionada.
- Próximo incremento: fase 4, consulta determinística de tarefas fictícias, contratos e validação de chamadas. Antes de depender de tool calling local, avaliar se o modelo solicita a ferramenta corretamente e recusa ferramentas/argumentos inválidos no código.

## Fase 4 — incremento implementado em 10/12/2026

- Consulta fictícia somente leitura registrada e validada no código; filtros de categoria/status determinísticos.
- Ciclo Ollama com uma ferramenta e até duas inferências, prazo global e tratamento de falhas. OpenAI com ferramentas permanece fora deste incremento.
- Testes direcionados cobrem consulta, resultado vazio, argumentos inválidos, ferramenta desconhecida, falha, limite do ciclo e prazo compartilhado. Avaliação real passou em dois casos.
- Próximo incremento proposto: ampliar a avaliação de seleção de filtros/fidelidade antes de implementar histórico (fase 5), definindo retenção/exclusão antes de dados reais.

## Agenda somente leitura antecipada — 10/12/2026

Decisão do usuário: antecipar Google Calendar somente leitura, começando por dados simulados. Implementada consultar_eventos com intervalo, fuso, sobreposição e dados de demonstração de dia inteiro/ocorrências recorrentes. Integrada ao ciclo Ollama existente e coberta por testes simulados. Não equivale a concluir as fases de agenda ou OAuth.

Próximo incremento proposto: avaliar seleção da ferramenta/período e fidelidade da resposta com o modelo local sobre a agenda simulada. Depois preparar integração OAuth de leitura, minimização de dados, falhas e revogação antes de consultar conta real. Histórico e edição de tarefas ficam adiados nesta sequência.

## Datas relativas e avaliação local — 10/12/2026

Implementados períodos hoje/amanha/esta_semana resolvidos pelo código no fuso IANA solicitado, com relógio único por mensagem e contexto temporal fornecido ao modelo. Datas explícitas continuam disponíveis; modos não podem ser misturados. Semana definida de segunda inclusiva a segunda exclusiva. Nenhum parser geral de expressões foi implementado.

Avaliações reais da agenda simulada registradas em reports/calendar-*.json, incluindo falhas intermediárias. Períodos relativos foram solicitados corretamente na primeira rodada com esse suporte. Testes determinísticos cobrem virada do dia/ano, ano bissexto, início/fim de semana, fuso e contexto/execução com referência única. A agenda continua simulada; OAuth de leitura é o próximo marco proposto, mantendo ressalvas sobre fidelidade do modelo.

Resultado final dos passos 1 e 2: 121 testes passaram; avaliação real com 7/8 intervalos corretos e 3/3 períodos relativos resolvidos pelo código. Permanecem erro de fim inclusivo e ressalvas textuais em eventos noturnos/dia inteiro. Evidências e revisão manual em reports/CALENDAR_EVALUATION.md e calendar-*.json. Modelo descarregado e servidor temporário encerrado. Antes de confiar na agenda real, priorizar essas correções; OAuth não foi implementado.

## Preparação do front-end — 10/12/2026

- [x] Criar `frontend/` com documentação inicial, a pedido do usuário.
- Interface, escolha de stack e dashboard/PWA continuam pendentes; a criação da pasta não conclui a fase de front-end.

## Incremento de confiabilidade e preparação Google — 15/12/2026

- Implementados fim inclusivo convertido pelo código e apresentação determinística da agenda, sem segunda inferência.
- Implementados adaptador Google somente leitura e CLI OAuth desktop (PKCE, state, armazenamento privado, renovação, revogação), ainda sem validação em conta real.
- Padrão continua simulado. Próximo marco: credenciais locais do usuário, consentimento OAuth e consulta real conferida manualmente, sem relatórios contendo dados pessoais.
- Histórico, edição, automações e interface continuam adiados. Não declarar a integração real validada pelos testes simulados.

## Direção visual do front-end — 15/12/2026

- [x] Auditar img_marca e registrar briefing em frontend/DESIGN_BRIEF.md.
- Direção solicitada: experiência cinematográfica, interação com ponteiro e Three.js.
- Pendentes: recorte da primeira tela, referências, identidade canônica, protótipo responsivo e integração. Isso antecipa planejamento visual da fase 9, sem concluir dashboard/PWA ou escolher stack.

### Marca — estudo de 15/12/2026

- [x] Comparativo inicial de quatro conceitos para `bebel.` e “b” personalizado.
- [ ] Escolher direção, refinar geometria e produzir vetor e versões pequenas. Nome sem “Assistance” definido; símbolo final pendente.

- Revisão da marca: monogramas iniciais rejeitados; quatro estudos de laço com pata produzidos. Próximo passo: selecionar e refinar essa nova direção.

- [x] Selecionar direção da marca: opção 01, laço/infinito com pata central, como tributo à Bebel.
- [x] Produzir estudo horizontal ao lado de `bebel.` em fundos claro e escuro.
- [ ] Validar refinamento horizontal e preparar arte vetorial com testes de redução.

- [x] Criar quatro SVGs transparentes da direção escolhida: logo claro/escuro e símbolo rosa/marfim.
- Ajustes futuros de proporção e legibilidade em favicon podem ser feitos conforme aplicações reais; arquivos vetoriais entregues.

## Validação da conexão Google — 15/12/2026

OAuth autorizado pelo usuário e consulta real de hoje concluída pelo registro de ferramentas. Pendente avaliação do fluxo completo com Ollama e conta real; leitura validada não conclui a fase de agenda com edição.

## Referências do front-end — 15/12/2026

Direção visual confirmada com Active Theory como principal referência; próxima entrega proposta é protótipo da abertura com acesso ao painel e reação suave ao ponteiro.

## Protótipo cinematográfico — 15/12/2026

- [x] Protótipo executável da abertura com Bebel oficial, Three.js e partículas reativas.
- [x] Layout responsivo, pausa e prévia navegável do painel.
- [ ] Revisar direção visual e movimento com o usuário, otimizar carregamento e testar em dispositivos físicos.
- [ ] Implementar painel real e contrato de integração com API. Dashboard/PWA da fase 9 ainda não concluídos.

## Refinamento cinematográfico — 15/12/2026

- [x] Refinar profundidade com geometria 3D iluminada, atmosfera, perspectiva e aproximação de entrada.
- [x] Tornar interação das partículas mais perceptível com repulsão, arrasto e brilho.
- [ ] Medir desempenho em dispositivos físicos e revisar intensidade visual com o usuário; sem ampliar escopo do painel nesta revisão.

## Abertura imersiva contínua — 15/12/2026

- [x] Substituir composição com seção inferior por abertura imersiva de tela única.
- [x] Distribuir partículas de borda a borda com cobertura recalculada por proporção da tela.
- [ ] Medir custo do campo mais denso no celular físico e revisar o resultado com o usuário.

## Redesign com novos gráficos e Figma — 15/12/2026

- [x] Auditar novos materiais e selecionar elementos sem faixas/marcas incorporadas.
- [x] Criar abertura desktop/móvel e painel editáveis no Figma, na equipe Zela.
- [x] Refazer interface com tipografia do guia, assets WebP, objetos em camadas e painel demonstrativo navegável.
- [x] Verificar responsividade e interações locais.
- [ ] Medir desempenho em dispositivo físico, revisar design e conectar painel à API em incremento próprio. Não conclui dashboard integrado, histórico ou PWA.

## Mascote na conversa e universo ampliado — 15/12/2026

- [x] Mascote na conversa vinculada à ociosidade, digitação, preparação e resposta da demonstração.
- [x] Cancelamento/limpeza de estados e proteção contra envio duplicado, com testes determinísticos.
- [x] Mais gráficos de marca e campo de partículas ampliado, compartilhado com a conversa.
- [ ] Medir FPS e comportamento com teclado virtual em celular físico; revisar intensidade visual.
- [ ] Conectar os estados ao ciclo real da API em incremento próprio; a pausa atual de preparação é explicitamente simulada.

## Incremento visual concluído — 15/12/2026

- [x] Redesign responsivo guiado por web-design-guidelines, sem Figma nesta rodada.
- [x] Portal e aura Lottie autorais, validação no player oficial e integração decorativa com pausa.
- [x] Preservar estados da conversa e validar 9 testes, build e breakpoints móveis.
- [ ] Medir FPS/memória em celular físico e revisar pacote principal acima de 500 kB.
- [ ] Validar com leitor de tela e movimento reduzido do sistema em dispositivo físico.

Conexão real com backend permanece etapa separada.

## Incremento visual realizado — 15/12/2026

Landing contínua implementada sobre o protótipo: seções no mesmo documento, cenário persistente, navegação por âncoras e entradas suaves. Revisão visual pelo usuário e medição física de desempenho continuam pendentes. Integração da interface com IA segue separada.

Revisão das skills concluída em 15/12/2026: continuidade de Lottie, hierarquia de títulos, foco e navegação nativa corrigidos. Avaliação em aparelho físico e otimização de bundle permanecem pendentes.

## Ajuste de direção visual — 16/12/2026

Decisão adotada: front-end pessoal, cinematográfico e interativo, sem objetivo comercial. Pendente: revisar a composição atual para essa experiência, sem exigir estrutura de landing page de produto. Esta atualização registra direção, não implementação.

## Incremento visual realizado — 16/12/2026

Símbolo laço/pata com metal líquido integrado à abertura com Paper Shaders, mantendo a stack. Pendente: avaliação visual pelo usuário e verificação em celular físico antes de ampliar efeitos.

## Incremento visual — 16/12/2026

Implementadas abertura com foco na mascote, resposta do metal ao ponteiro e atmosferas por modo com transição Lottie. Regra pessoal aprovada registrada. Pendente: revisão visual pelo usuário, desempenho/acessibilidade físicos e integração de conversa em incremento próprio.

## Marco implementado — Companion Experience (16/12/2026)

- [x] Viewport única, mascote oficial, design tokens e ambiente 2.5D.
- [x] Dock, módulos contextuais, comandos, modos e iluminação.
- [x] Texto no contrato real da API, estados honestos e validação visual desktop/móvel.
- [ ] Fontes/resultados estruturados, voz, anexos e histórico persistente.
- [ ] Aprovação segura vinculada aos argumentos e execução idempotente antes de ações externas.
- [ ] Medição física de desempenho e auditoria completa de acessibilidade.

## Incremento visual implementado — 16/12/2026

- [x] Partículas densas responsivas, mouse tracker e gráficos oficiais reativos.
- [x] Pausa integrada e atenuação Foco/Chat; validação visual desktop/móvel.
- [ ] Medir FPS/bateria em aparelho físico e ajustar densidade conforme resultado.

## Ajuste do seletor — 16/12/2026

[x] Correção da sobreposição do seletor de modos e acabamento liquid glass; validado desktop/móvel.


## Preparação de publicação — 16/12/2026

- [x] Atualizar README com imagens e instruções reais de execução.
- [x] Excluir materiais pessoais e fontes pesadas não necessárias ao build.
- [x] Documentar revisão de publicação e limites de segurança.
- [ ] Publicar bebel-assistance no GitHub e verificar o conteúdo remoto.
