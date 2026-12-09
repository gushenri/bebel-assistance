# Progresso

Atualizado em 09/12/2026, referência America/Sao_Paulo.

## Estado atual

- Modo: implementação direta com explicações, sem exercícios obrigatórios.
- Fases 0 a 2: documentação, ambiente, Git, saúde e entrada validada de mensagens implementados.
- Fase 3 em andamento: SDK oficial OpenAI instalado e integração assíncrona de texto implementada em integrations/openai_client.py.
- Configuração em config.py e .env.example; leitura somente do ambiente, sem carregar .env automaticamente.
- IA desativada por padrão e sem modelo padrão. A confirmação offline de POST /messages foi preservada.
- Quando habilitada no servidor com chave e modelo, a rota retorna resposta de IA e tokens. Uma chamada por mensagem, sem retries, máximo padrão 256 tokens e timeout de 20 segundos.
- Erros de configuração, autenticação, conexão, cota, prazo e saída incompleta tratados sem exposição de detalhes privados.
- Nenhuma credencial real foi lida, criada ou configurada. Nenhuma chamada real, compra de crédito ou alteração na conta do provedor foi feita.
- Não existe memória, ferramenta ou limite financeiro acumulado implementado.
- Servidor anterior do usuário não foi alterado; precisa ser reiniciado para carregar mudanças e configuração.

## Próximo passo

O autor perguntou se consegue chave pelo Codex e como funciona teto de gastos. Explicar criação da chave na plataforma de API, separação de cobrança, tokens e controles de gasto. Modelo e orçamento ainda não definidos. Não autorizar chamada paga por inferência; prosseguir com preparação e testes sem custos até definição.

Depois das escolhas, orientar configuração privada da chave e fazer uma primeira chamada pequena explicitamente autorizada. Não pedir chave no chat nem mostrar variáveis secretas.

## Verificações

- 40 testes passaram com SDK real e transporte simulado, sem rede ou gasto.
- Casos cobertos: validação HTTP, offline, sucesso de IA, parâmetros, configuração inválida, chave/modelo ausentes, erros HTTP, timeout de rede e global, saída vazia/incompleta, uso ausente e segredo redigido.
- Dependências diretas/transitivas registradas e pip check sem conflitos.
- Documentação, contrato e exclusão do .env.example/.env verificados antes do commit.
