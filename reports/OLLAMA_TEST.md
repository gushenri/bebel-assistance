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
