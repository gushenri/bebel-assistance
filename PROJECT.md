# Bebel — requisitos e objetivos

## Visão

Assistente pessoal para a rotina pessoal, acadêmica e profissional. O projeto também é uma formação prática em engenharia de software, IA, automação, segurança e infraestrutura. O aprendizado ocorre acompanhando a implementação: explicar previamente cada etapa e detalhar o papel e funcionamento dos componentes durante a construção, sem exercícios ou avaliações obrigatórias.

Usuário inicial: o próprio autor. Plataformas futuras: iPhone e MacBook, por dashboard e PWA; integração futura com Siri e voz.

## Direção do front-end — decisão de 16/12/2026

Site de uso pessoal. O objetivo visual é uma experiência cinematográfica, interativa e diferente, centrada na presença da Bebel. Não há objetivo de vender um produto; apresentação comercial, argumentos de venda e funil de conversão não orientam a interface.

Atmosfera, profundidade, composição e resposta às interações conduzem a experiência. Textos devem ajudar no uso, com acesso claro à conversa e aos controles. Movimento deve respeitar pausa, movimento reduzido e uso por toque/teclado. Esta é uma direção adotada; a revisão visual correspondente ainda não foi implementada.

## Capacidades progressivas

- Agente central com comunicação por texto e, depois, voz.
- Gmail e gerenciamento de e-mails.
- Instagram e LinkedIn exclusivamente por APIs oficiais, sujeitos a permissões e disponibilidade verificadas na fase correspondente.
- Notícias personalizadas, agenda, tarefas e automações programadas.
- Memória persistente, histórico de atividades e notificações inteligentes.
- Dashboard, PWA e central de aprovação de ações sensíveis.

## MVP proposto

Um usuário, execução local, entrada de texto, um provedor de LLM e uma ferramenta de consulta de tarefas fictícias. Começar com resposta sem ferramentas; depois adicionar consulta e persistência. A API será exercitada pela documentação interativa antes de construir uma interface própria.

### Critérios de aceitação

1. Receber uma pergunta e produzir resposta textual ou erro compreensível.
2. Consultar tarefas fictícias por chamada estruturada, sem inventar o resultado da consulta.
3. Recusar ferramenta desconhecida e argumentos inválidos no código da aplicação.
4. Encerrar execução ao atingir limites configurados de chamadas e tempo; controlar consumo de tokens e gasto estimado por solicitação.
5. Tratar indisponibilidade do provedor e falha da ferramenta, sem declarar sucesso inexistente.
6. Registrar identificador da execução, duração, ferramentas e status, sem segredos.
7. Na etapa de persistência, recuperar histórico após reinício com separação entre conversas.
8. Passar testes locais de sucesso, validação, limites e falhas, com provedor simulado.

### Fora deste primeiro MVP

Envio de e-mails, publicações, exclusões, contas reais, múltiplos usuários, execução autônoma em segundo plano, dashboard, PWA, voz e nuvem. Essas capacidades continuam no produto futuro.

## Restrições de qualidade

Segurança e testes em todas as fases; controle de custo; permissões mínimas; aprovação para ações sensíveis; dados externos tratados como não confiáveis; dependências justificadas; documentação que permita retomar o trabalho.

## Questões ainda abertas

- Usar o recorte de tarefas fictícias e o roadmap como proposta inicial, ajustável durante a construção.
- Escolher modelo e teto de gasto antes da primeira chamada paga.
- Definir retenção e exclusão de histórico antes de persistir dados reais.
- Validar versões e ferramentas do ambiente na fase 1.

## Requisito adotado — Personal AI Companion (16/12/2026)

Companion Mode é a entrada, em viewport dinâmica única, Bebel oficial protagonista. Navegação discreta, painéis contextuais, texto real, modos de foco/ambiente e estados ligados à execução. Não usar landing page/rolagem comercial. Voz, Mini Companion e módulos futuros só devem indicar execução quando integrados. Primeira implementação descrita em frontend/design/COMPANION.md.
