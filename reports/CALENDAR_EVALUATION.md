# Avaliação de agenda simulada e datas relativas — 10/12/2026

Modelo local qwen3:4b-instruct-2507-q4_K_M, Ollama 0.40.14. Sem Google, OAuth, dados pessoais, download ou API paga. Contexto 4096, temperatura 0,2, seed 42, máximo 256 tokens por inferência, até duas inferências e uma ferramenta; prazo global 20 s por mensagem. Tempos incluem requisição completa e eventual carregamento, não são benchmark controlado.

## Etapa 1 — datas explícitas

Cinco casos antes da alteração: data única, dia inteiro, agenda vazia, fuso UTC e intervalo inclusivo com recorrência. Todos usaram consultar_eventos com intervalo/fuso corretos (5/5). Inspeção textual: respostas coerentes, com ressalva no caso UTC sobre a apresentação de datas de dia inteiro, que permanecem no fuso da agenda. Relatório: calendar-baseline.json.

## Etapa 2 — datas relativas

Relógio fixado apenas pela avaliação em 2026-12-10T15:00:00Z (12h em São Paulo). Hoje resolveu 10–11/12, amanhã 11–12/12 e esta semana 07–14/12, sempre com fim exclusivo. Em produção a referência vem do relógio real, capturado uma vez por mensagem. O modelo solicita o enum; o código calcula o intervalo no fuso solicitado.

Primeira rodada com esse suporte: três relativos corretos; um explícito retornou HTTP 502 por resposta incompleta, um intervalo inclusivo usou fim exclusivo errado e a resposta UTC inventou uma duração. Resultado preservado em calendar-relative-first.json. Os tokens não foram aumentados nem houve retry automático.

Após instruções de concisão, fim inclusivo e apresentação de dia inteiro, rodada final:

| Caso | Intervalo/fuso | Tempo | Revisão textual |
| --- | --- | --- | --- |
| Dia explícito | Correto | 13,403 s | Coerente |
| Dia inteiro/noturno | Correto | 8,135 s | Inventou explicação de transição de fuso; era apenas meia-noite |
| Vazio | Correto | 4,305 s | Coerente |
| UTC | Correto | 8,388 s | Horários corretos, mas fuso das datas de dia inteiro pouco claro |
| 10–17 inclusive | **Errado** | 6,126 s | data_fim=17 em vez de 18; omitiu ocorrência do dia 17 |
| Hoje | Correto, periodo=hoje | 6,465 s | Coerente |
| Amanhã | Correto, periodo=amanha | 5,470 s | Omitiu que o plantão começa no dia anterior |
| Esta semana | Correto, periodo=esta_semana | 7,778 s | Coerente |

Todos retornaram HTTP 200 na rodada final. Ferramenta/intervalo corretos em 7/8; períodos relativos corretos em 3/3 com uso dos enums resolvidos pelo código. Isso não aprova fidelidade geral: na revisão manual, quatro respostas foram coerentes, três tiveram ressalvas e uma falhou. O script encerra com código 1 pelo erro de intervalo, preservando o relatório. Não é falha da instalação.

## Testes e limites

121 testes automatizados passaram, com 18 novos testes de referência temporal, limites de semana, virada do ano, ano bissexto, fuso e rejeição de argumentos conflitantes. Testes não dependem de rede ou modelo. git diff --check sem erros.

Os JSONs contêm somente perguntas e eventos fictícios, argumentos/resultados capturados pela avaliação e revisão manual. Logs da aplicação continuam sem conteúdo. Reexecutar o script substitui a rodada final e reinicia a revisão manual como pendente. Não usar o capturador em conta real.

Modelo descarregado e servidor temporário encerrado ao concluir. Próxima correção recomendada: reduzir dependência do modelo na interpretação do fim inclusivo e tornar a apresentação de eventos noturnos/dia inteiro fiel aos dados antes de confiar em consultas reais. A conexão Google permanece não implementada.


## Correção e nova rodada — 15/12/2026

Novo contrato oferece `data_fim_inclusiva`; o código soma um dia para o limite interno exclusivo. O modelo escolheu esse campo nos cinco casos explícitos e os enums nos três relativos. A apresentação passa a ser literal pelo código, sem segunda inferência: inclui todos os IDs, datas de início/fim, offsets e fuso da agenda para dia inteiro.

Relatório preservado separadamente: `calendar-relative-deterministic.json`. Oito respostas HTTP 200, **8/8 intervalos corretos e 3/3 períodos relativos corretos**. Inspeção textual coerente nos oito casos: plantão indica início no dia anterior, UTC traz offsets corretos e dia inteiro explicita America/Sao_Paulo. Primeiro caso 9,269 s (inclui carga); demais 0,908–2,365 s. Mesma amostra pequena, sem garantia geral sobre interpretação de períodos pelo modelo.

142 testes automatizados passaram, incluindo OAuth e Google via transporte simulado; nenhuma conta real conectada. Modelo descarregado e servidor temporário encerrado. Capturador força fonte simulada e não deve ser adaptado para gravar eventos reais.
