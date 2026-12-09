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
