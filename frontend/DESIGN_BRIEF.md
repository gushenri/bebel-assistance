# Front-end — auditoria visual e briefing

Revisão de 15/12/2026. Planejamento visual, sem interface implementada.

## Direção solicitada

Site cinematográfico, interação com o ponteiro e Three.js. Mascote com estados, incluindo dormindo, pensando e animada. Decisão do usuário: abertura cinematográfica com acesso ao painel, com Bebel, cenário e partículas reagindo suavemente ao ponteiro.

## Inventário inspecionado

Todos os arquivos estão em `img_marca/`. As oito imagens individuais possuem canal alfa; isso não garante recorte limpo ou ausência de fundo.

| Arquivo | Dimensões | Uso possível / observação |
| --- | --- | --- |
| BebelMascOficial.png | 1199 × 1312 | Pose principal em três quartos, referência de personagem |
| bebel-front.png | 1199 × 1312 | Vista frontal |
| bebel-perspective.png | 1312 × 1199 | Outra vista em três quartos |
| bebel-side.png | 1536 × 1024 | Vista lateral com fundo visível incorporado; não pronta para composição transparente |
| Bebel-Curious.png | 1199 × 1312 | Curiosa; candidata provisória a estado pensando |
| Bebel-happy.png | 1199 × 1312 | Feliz; candidata a sucesso/celebração |
| bebel-protective.png | 1199 × 1312 | Protetora/atenta; não precisa representar erro |
| bebel-sleeping.png | 1254 × 1254 | Dormindo |
| Guia de Identidade Bebel Assistance.png | 1672 × 941 | Referência de marca; logos, ícones e exemplos estão incorporados na prancha |

## Ajustes de imagem

- Confirmar a versão canônica: guia com laço rosa versus imagens individuais com dois laços ciano. Decisão confirmada: Bebel oficial com laços ciano e cores do guia.
- Revisar recortes sobre fundos escuro, claro e rosa. Há halos claros e resíduos vermelhos/amarelos visíveis em várias bordas, especialmente perto das patas e do pelo.
- Padronizar escala, ponto de apoio, enquadramento e margens dos estados antes de transições. Poses distintas não formam automaticamente uma sequência de animação.
- Preservar originais. Produzir versões web derivadas depois de validar qualidade e peso; não ampliar artificialmente os arquivos para simular mais detalhe.
- Solicitar logos e símbolo isolados em SVG, ou PNG transparente em boa resolução se não houver vetor. A prancha serve de referência, não de fonte final para extrair todos os elementos.

## Estados propostos, ainda não implementados

| Estado da interface | Imagem / material | Gatilho proposto |
| --- | --- | --- |
| Disponível | Oficial | Interface pronta para receber mensagem |
| Pensando | Curiosa provisoriamente, ou nova pose concentrada | Requisição aguardando resposta |
| Respondeu | Oficial | Resposta recebida; texto continua sendo o principal retorno |
| Sucesso | Feliz | Operação confirmada pelo sistema |
| Descansando | Dormindo | Inatividade visual, sem prometer serviço em segundo plano |
| Falha / desconectada | Pose neutra existente e mensagem explícita | Erro real da API; não depende somente de cor ou expressão |

Falar/ouvir são futuros: não representar microfone ativo ou voz funcional antes de implementar esses recursos. Não é necessário gerar uma imagem para cada erro.

## Ponteiro e profundidade

Os PNGs permitem composição em planos, deslocamento suave e troca de estados. Three.js pode compor o cenário, luzes e partículas; isso não transforma a mascote em volume 3D.

Para olhos e cabeça articulados, solicitar camadas separadas com áreas ocultas reconstruídas, ou modelo GLB/glTF texturizado com rig e animações. Um GLB estático também não garante articulação. Modelo 3D não é requisito para o primeiro protótipo com as imagens existentes.

Direção adotada: Bebel em primeiro plano, cenário e partículas com reação suave ao ponteiro; halo e profundidade ao fundo são propostas de composição. Manter cursor legível e controles convencionais. No toque, a interface deve funcionar sem hover; oferecer movimento reduzido e composição estática quando necessário. Efeitos intensos concentrados na abertura, com leitura estável no chat.

## Materiais e respostas para enviar

Prioridade para desenhar a primeira tela:

1. Duas ou três referências de sites, vídeos curtos ou capturas, indicando o que interessa em cada uma: entrada, movimento, composição ou navegação.
2. Finalidade inicial: apresentação da Bebel, painel para usar a assistente, ou apresentação com acesso ao painel.
3. Confirmar mascote canônica e se a paleta/tipografia da prancha é definitiva. A prancha cita Space Grotesk, Manrope e IBM Plex Mono; valores de cor devem ser confirmados em texto ou arquivo de origem.
4. Logo e símbolo isolados, se disponíveis. Informar se não existem; podem ser preparados em incremento próprio.
5. Descrever o mouse tracker desejado: luz seguindo o ponteiro, cenário com parallax, mascote inteira inclinando ou olhos/cabeça acompanhando.

Complementos úteis, sem bloquear o protótipo:

- Pose pensando/concentrada com mesma aparência e enquadramento da oficial.
- Arquivo editável do guia e originais com recorte melhor, se existirem.
- Camadas ou modelo 3D somente se a articulação fizer parte do escopo escolhido.
- Preferência por entrada automática curta ou experiência guiada por rolagem; qualquer áudio precisa de controle do usuário.

## Estrutura proposta para revisão

Apresentação: abertura com Bebel e chamada principal → capacidades reais → acesso à assistente. Painel: conversa como foco → resumo de agenda/tarefas → estado da conexão e configurações. Recursos ainda não implementados devem ser identificados como demonstração ou omitidos.

Antes de implementar, desenhar composição desktop e móvel, hierarquia de texto, botões, campo de mensagem, cartões, foco de teclado, carregamento, vazio e falha. Definir cores por função, tipografia, espaçamento, bordas, contraste e movimento. Esses itens podem ser produzidos durante o desenvolvimento; o usuário não precisa fornecer um design system pronto.

## Próximo incremento proposto

Com o recorte da primeira tela e referências, criar protótipo local com os assets existentes e estados simulados identificados. Escolha de stack, dependências, implementação Three.js e integração à API ainda pendentes. Não há modelo 3D, animações prontas ou aplicação executável nesta entrega.

## Referências fornecidas pelo usuário

- Principal: https://activetheory.net — observados no navegador cena escura em tela cheia, elemento central metálico, luz atmosférica e navegação discreta. Inspiração para composição imersiva, a adaptar à identidade Bebel. Não foi inspecionada a implementação interna nem comprovada toda a interação com o ponteiro.
- https://www.astandpartners.co.uk/work — observados espaço amplo, tipografia discreta e destaque para imagens de projetos. Referência secundária de hierarquia e respiro.
- https://www.danielaristizabal.net — portfólio visual fornecido como referência secundária; parte das mídias não carregou no navegador da revisão, limitando avaliação de movimento.

Proposta para Bebel: cena escura com mascote em destaque, halo rosa, acentos ciano, partículas em diferentes profundidades e acesso ao painel sempre claro. Usar PNG da mascote no primeiro protótipo; movimento de câmera/planos não equivale a personagem articulada. Símbolo metálico ou laço 3D é opcional e pode ser construído posteriormente. Nenhum asset dos sites de referência será reutilizado.

## Implementação inicial

Abertura e prévia do painel implementadas em 15/12/2026. Estado executável e limitações em README.md desta pasta. Propostas anteriores sobre stack e protótipo foram superadas por essa implementação; articulação e painel real seguem pendentes.

## Redesign adotado — 15/12/2026

Direção e materiais atualizados em [design/README.md](design/README.md). Figma criado na equipe Zela: https://www.figma.com/design/RexMqukx9I0zNK1RTQurL4. Esta revisão substitui a composição anterior com arcos: Bebel central, esculturas holográficas/cromadas, tipografia oficial, campo contínuo e painel demonstrativo. Assets preservados, derivados WebP e fontes locais implementados.

## Direção pessoal confirmada — 16/12/2026

Este esclarecimento substitui a orientação anterior de apresentação de capacidades: o site é de uso pessoal e busca uma experiência cinematográfica, interativa e visualmente diferente. Não precisa vender a Bebel como produto. A estrutura contínua existente não deve ser tratada como exigência de landing page comercial.

Direção adotada: privilegiar cena, presença da mascote, profundidade e resposta às interações; manter textos de uso breves e acesso claro à conversa e aos controles. Proposta para o próximo incremento: revisar composição e seções atuais conforme essa direção, preservando acessibilidade e limites de desempenho. Nenhuma alteração de interface foi feita nesta atualização.
