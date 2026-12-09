# Progresso

Atualizado em 09/12/2026, horário de referência America/Sao_Paulo.

## Estado atual

- Modo: implementação direta com explicações durante o trabalho, sem exercícios obrigatórios.
- Fases 0 e 1: documentação, ambiente Python 3.13 e Git preparados.
- Fase 2: base HTTP implementada com `GET /health` e `POST /messages` em backend/app/main.py.
- Mensagem obrigatória, string estrita de 1 a 4.000 caracteres; rejeita whitespace puro, campos extras e tipos incorretos. JSON inválido e dados fora do contrato retornam 422.
- Confirmação HTTP 200 com `status: received`, detalhe de IA desconectada e `ai_enabled: false`.
- Mensagem não é salva, enviada externamente ou executada. Nenhuma IA, banco ou credencial configurados.
- Documentação interativa em /docs inclui a operação POST.
- Dependências mantidas; sem instalações novas neste incremento.
- Git local na branch main, sem remoto.
- O usuário iniciou seu próprio servidor na porta 8000 anteriormente; este incremento não encerrou nem reiniciou esse processo. Reiniciar manualmente para carregar o novo código.

## Próximo passo

Fase 3: escolher provedor/modelo e teto de gasto antes da primeira chamada paga, configurar credencial fora do Git e implementar a primeira resposta real de IA com limites, prazo máximo e tratamento de falhas. Não inventar credenciais nem presumir orçamento aprovado.

## Verificações do incremento

- Suíte completa: 18 testes passaram sem avisos, cobrindo saúde, mensagens válidas, limites, tipos inválidos, campos extras e JSON malformado.
- pip check: nenhuma dependência quebrada.
- Contrato OpenAPI e documentação local verificados.
- Nenhuma chamada externa ou servidor adicional necessário aos testes deste incremento.
