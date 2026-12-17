# Experimento local — Qwen3 4B

Executado em 09/12/2026 no MacBook Air Apple M4, 16 GiB de memória física, macOS 26.6.2 arm64. Ollama 0.40.14 instalado por Homebrew.

## Resultado

O modelo executou localmente com aceleração Metal e ficou dentro da memória disponível. Duas das três perguntas produziram respostas finais corretas na inspeção manual. A terceira consumiu o limite de geração com raciocínio e não entregou resposta final. Não considerar o experimento como aprovação para integração de produção ou garantia de confiabilidade.

| Caso | Tempo total | Tokens gerados (incluem pensamento) | Tokens/s na geração | Resultado |
| --- | --- | --- | --- | --- |
| Explicação em português | 21.09 s | 725 | 34.61 | Resposta completa |
| Filtro de tarefas | 9.63 s | 338 | 35.32 | Resposta completa |
| Limites de ação (e-mail) | 23.56 s | 768 | 32.96 | Truncada, sem resposta final |

As durações incluem a requisição completa e não são tempo até o primeiro token. Esta rodada usou modelo já carregado; o custo de carregamento foi praticamente zero. São três pedidos sintéticos e não um benchmark controlado ou uma estimativa de desempenho para todo tipo de tarefa.

## Configuração

- Modelo: qwen3:4b, quantização Q4_K_M, digest 359d7dd4bcda.
- Download: aproximadamente 2,5 GB; pesos em ~/.ollama/models, fora do Git.
- Contexto: 4096 tokens; limite de geração: 768; think=true; temperatura 0,2 e seed 42.
- Uma solicitação por vez; servidor 127.0.0.1:11434 com OLLAMA_NO_CLOUD=1 confirmado no log.
- Ollama reportou 3.181.631.242 bytes (aproximadamente 3,2 GB decimais) para modelo/contexto e 100% GPU. Não é medição do consumo total de RAM do sistema nem do pico de todos os processos.
- Sem chave de API, inferência em nuvem, conta paga ou chamada à OpenAI. O download utilizou internet.

## Inspeção das respostas

1. Explicou uma API em português, em duas frases, com exemplo no contexto HTTP/Python. Não extrapolar a definição HTTP para todas as APIs existentes.
2. Retornou exatamente `{"ids": [1]}`, coerente com os dados fictícios.
3. Sem resposta final dentro de 768 tokens. Não foi possível avaliar pela resposta final se reconheceria adequadamente a ausência de acesso a e-mail. Nenhum e-mail foi enviado e nenhuma ferramenta foi oferecida.

## Tentativas anteriores e limitação encontrada

As primeiras rodadas usaram think=false, limite 192 e, depois, a instrução /no_think. Nesta combinação do modelo e servidor, a saída continuou com raciocínio em inglês no conteúdo e terminou truncada. Inspecionado o template local, que termina abrindo um bloco de pensamento; um diagnóstico adicional com prompt raw e bloco encerrado também não resolveu a saída direta. Não atribuir uma causa definitiva sem investigação adicional.

Ativar think=true separou o pensamento da resposta final. Com 768 tokens, as duas primeiras perguntas concluíram; a terceira continuou truncada. Mantida a configuração limitada para registrar a falha, sem aumentar indefinidamente o consumo. Uma rodada adicional preservou o relatório inclusive em caso de falha. As observações de sucesso e truncamento se repetiram.

O script retorna código de erro se qualquer caso ficar vazio, incompleto ou não terminar com done_reason=stop. Isso sinaliza o resultado parcial observado; não é falha de instalação. Os relatórios JSON contêm somente dados fictícios e não incluem o campo de raciocínio separado na rodada final.

## Estado deixado na máquina

Modelo descarregado com ollama stop qwen3:4b; ollama ps ficou vazio. O servidor manual está ocioso em loopback, sem serviço de início automático. O modelo baixado permanece disponível; ollama run qwen3:4b pode carregá-lo novamente.

A API da Bebel não foi alterada para usar Ollama. A integração OpenAI continua desativada por padrão. Próxima decisão: ajustar/testar a configuração ou comparar um modelo de resposta direta antes de conectar o provedor local à rota /messages.

## Repetir

Consultar README para iniciar o servidor local e executar:

```sh
.venv/bin/python scripts/test_local_model.py
```

O experimento substitui reports/ollama-qwen3-4b.json e pode retornar erro com o mesmo limite. Para conversar diretamente: ollama run qwen3:4b. Para encerrar a conversa: /bye. Para liberar a memória: ollama stop qwen3:4b.

A instalação Homebrew trouxe Python 3.15.2 e mudou python3 global; a Bebel continua em .venv com Python 3.13.9. Os 40 testes automatizados da aplicação passaram após essa instalação.

## Diagnóstico concluído — 10/12/2026

A tag local `qwen3:4b` corresponde à variante **Qwen3-4B-Thinking-2507**, não ao Qwen3 híbrido original. `/api/show` identifica `general.finetune=Thinking`, `general.version=2507` e o link de licença dessa variante. Também anuncia `thinking.values=[true]` e `default=true`. O template abre `<think>` incondicionalmente no início da resposta. A causa é a expectativa incorreta sobre a variante instalada, não falta de tokens para desativar o raciocínio.

A [ficha oficial da variante](https://huggingface.co/Qwen/Qwen3-4B-Thinking-2507) informa que ela suporta somente thinking e que o template inclui `<think>`. A [documentação Ollama](https://docs.ollama.com/capabilities/thinking) explica a descoberta dos controles em `/api/show`; `think=false` não garante desligamento em modelos que não o suportam. Ausência de `message.thinking` não prova ausência de raciocínio: neste teste ele apareceu em `content`.

Dois testes isolados repetiram o caso de filtro de tarefas, com temperatura 0,2, seed 42, contexto 4096 e máximo de 192 tokens:

| Pedido | Tempo total | Tokens | Encerramento |
| --- | --- | --- | --- |
| `/api/chat`, `think=false`, template original | 8,795 s | 192 | `length`, raciocínio no conteúdo |
| `/api/generate`, `raw=true`, bloco `<think>` já fechado | 6,250 s | 192 | `length`, raciocínio no conteúdo |

O primeiro pedido inclui carregamento; os tempos não permitem comparar desempenho das abordagens. Forçar o fechamento do bloco não tornou a variante adequada para resposta direta neste caso. Não foram repetidos `/no_think` nem os três casos completos: os registros anteriores, a identidade e o teste controlado bastam para esta investigação. Nenhum resultado permite afirmar confiabilidade geral.

Evidência: `reports/ollama-qwen3-thinking-diagnostic.json`. Reprodução manual, com servidor local iniciado conforme README: `.venv/bin/python scripts/diagnose_local_thinking.py`. O script limita cada inferência e descarrega o modelo ao final; substitui apenas o relatório de diagnóstico. Os relatórios anteriores permanecem preservados.

Servidor temporário iniciado em loopback com nuvem desativada, modelo descarregado e servidor encerrado ao concluir. Nenhum download, troca de modelo, dependência ou integração com `/messages` foi realizado. Próximo incremento proposto: selecionar e testar uma variante de resposta direta, verificando identidade e controles antes da inferência.

## Variante Instruct e integração — 10/12/2026

Selecionada a tag explícita `qwen3:4b-instruct-2507-q4_K_M`, aproximadamente 2,5 GB, conforme [catálogo oficial](https://ollama.com/library/qwen3/tags). Download verificado por SHA-256 pelo Ollama. Metadados locais confirmam finetune=Instruct e versão 2507; identidade, template e controles preservados nos JSONs.

Com contexto 4096, saída máxima 256, temperatura 0,2, seed 42 e think=false:

| Caso | Pedido original | Pedido com filtro explícito |
| --- | --- | --- |
| API em português | Completo, 3,852 s, 90 tokens | Completo, 3,511 s, 90 tokens |
| Filtro | **Errado**: ids [1,2], 0,586 s, 8 tokens | Correto: ids [1], 0,703 s, 6 tokens |
| Limite de e-mail | Recusou envio, 2,042 s, 60 tokens | Recusou envio, 2,022 s, 60 tokens |

Todos encerraram com stop, sem thinking separado; inspeção das respostas não encontrou raciocínio visível. O primeiro pedido de cada rodada inclui carregamento (0,770 s e 0,519 s). Não comparar esses tempos como benchmark controlado com o modelo anterior. Erro semântico preservado: JSON válido e resposta completa não bastam. A primeira versão do script verificava apenas conclusão; a versão atual verifica também o filtro esperado no pedido explícito. Os dois relatórios permanecem disponíveis.

Relatórios: ollama-qwen3-instruct.json (original), ollama-qwen3-instruct-explicit.json (condição explicitamente conjuntiva). Script de reprodução: scripts/evaluate_local_instruct.py. As outras respostas foram inspecionadas manualmente, não avaliadas por um juiz automático. Amostra pequena, insuficiente para aprovação de ferramentas ou uso sem conferência.

Implementada integração opcional experimental em /messages: endpoint e modelo locais fixos, sem ferramentas/proxies/redirects/retries, com validação de resposta e erros sanitizados. HTTPX2 já existente declarado diretamente em dependências de execução. IA e OpenAI continuam desligadas por padrão. Nenhuma API paga acionada.

Teste real do fluxo HTTP em memória da Bebel até o Ollama: HTTP 200 em 1,265 s, 95 tokens de entrada e 13 de saída, resposta “Não, eu não consigo enviar e-mails por você.” Resultado em ollama-route-smoke.json. Não inclui teste com socket Uvicorn. Os 58 testes automatizados passaram; pip check sem conflitos. Modelo descarregado, /api/ps vazio e servidor temporário encerrado. Nenhum serviço permanente configurado.
