# Progresso

Atualizado em 09/12/2026, referência America/Sao_Paulo.

## Estado atual

- Modo: implementação direta com explicações, sem exercícios obrigatórios.
- Fases 0 a 2 implementadas: documentação, ambiente Python 3.13, Git, saúde e entrada de mensagens.
- Fase 3: integração OpenAI preparada, testada por simulação e desativada por padrão. Sem modelo ou orçamento pagos definidos.
- O usuário escolheu experimentar IA local no MacBook Air M4 com 16 GiB.
- Instalado Ollama 0.40.14 por Homebrew; baixado qwen3:4b Q4_K_M (aproximadamente 2,5 GB).
- Servidor iniciado manualmente em 127.0.0.1:11434, nuvem desativada, contexto 4096, uma requisição por vez. Sem serviço de login configurado.
- Experimento independente em scripts/test_local_model.py; resultados e avaliação em reports/OLLAMA_TEST.md e JSONs associados.
- Modelo reportado com cerca de 3,2 GB e 100% GPU. Rodada final: 21,09 s e 9,63 s para duas respostas completas; terceira truncada em 23,56 s, sem resposta final.
- think=false, /no_think e limite 192 não produziram saída direta útil nesta instalação. think=true e limite 768 separaram resposta de raciocínio, mas não resolveram todos os casos. Não apresentar como integração estável concluída.
- Modelo descarregado da memória ao final; servidor manual deixado ocioso para uso do usuário. Arquivo baixado mantido.
- Homebrew instalou Python 3.15.2 como dependência e mudou python3 global. Usar .venv/bin/python para Bebel, ou python3.13 para recriar ambiente. Os 40 testes existentes passaram.
- Nenhuma chave real, compra, envio de e-mail, chamada OpenAI ou integração Ollama na rota /messages foi realizada.

## Próximo passo

Ajustar a configuração local ou comparar um modelo de resposta direta para reduzir latência/truncamento. Depois, implementar um provedor local na Bebel com limites e tratamento de falhas, mantendo a opção OpenAI desligada. Não prometer funcionamento de ferramentas só por rodar um modelo local.

## Verificação

- Download verificado pelo Ollama por SHA-256.
- API local exercitada com dados fictícios; dois casos corretos e um truncado, resultados preservados. O script retorna erro intencionalmente nesse resultado parcial.
- Metadados de modelo/GPU/memória coletados de /api/ps e ollama ps.
- Modelo descarregado e ollama ps vazio; app e testes existentes preservados.
