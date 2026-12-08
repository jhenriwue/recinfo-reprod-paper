# Tabelas — qwen2.5-7b-8k

Formato: Step-EM/State-EM local (art.: valores do artigo p/ ChatGPT).
NP = taxa de respostas não parseáveis (contam 0 nas métricas).
Estrito = parser do upstream (só a 1ª linha da resposta, Apêndice D);
leniente = quebras de linha colapsadas antes do parsing.

## Tabela 1 — parsing estrito (upstream)

| Instrução | Língua | 2-shot | 3-shot | 5-shot | n | multilinha |
|---|---|---|---|---|---|---|
| Normal | NL | 100%/100% (art.: 22%/92%) | 100%/100% (art.: 34%/93%) | 100%/100% (art.: 36%/95%) | 2/2/2 | 0% 0% 0% |
| Normal | SL | 0%/95% (art.: 19%/92%) | 50%/98% (art.: 22%/93%) | 0%/95% (art.: 52%/96%) | 2/2/2 | 0% 0% 0% |
| Contraintuitiva (NL) | NL | 0%/85% (art.: 10%/77%) | 0%/88% (art.: 6%/75%) | 50%/98% (art.: 0%/84%) | 2/2/2 | 0% 0% 0% |
| Contraintuitiva (NL) | SL | 0%/80% (art.: 13%/89%) | 0%/92% (art.: 20%/90%) | 0%/68% (art.: 12%/90%) | 2/2/2 | 0% 50% 100% |
| Contraintuitiva (troca T/F) | NL | 0%/90% (art.: 6%/72%) | 0%/90% (art.: 2%/69%) | 50%/92% (art.: 2%/79%) | 2/2/2 | 50% 50% 100% |
| Contraintuitiva (troca T/F) | SL | 50%/85% (art.: 19%/85%) | 50%/98% (art.: 14%/87%) | 50%/92% (art.: 12%/89%) | 2/2/2 | 0% 0% 0% |

## Tabela 1 — parsing leniente

| Instrução | Língua | 2-shot | 3-shot | 5-shot | n | multilinha |
|---|---|---|---|---|---|---|
| Normal | NL | 100%/100% (art.: 22%/92%) | 100%/100% (art.: 34%/93%) | 100%/100% (art.: 36%/95%) | 2/2/2 | 0% 0% 0% |
| Normal | SL | 0%/95% (art.: 19%/92%) | 50%/98% (art.: 22%/93%) | 0%/95% (art.: 52%/96%) | 2/2/2 | 0% 0% 0% |
| Contraintuitiva (NL) | NL | 0%/85% (art.: 10%/77%) | 0%/88% (art.: 6%/75%) | 50%/98% (art.: 0%/84%) | 2/2/2 | 0% 0% 0% |
| Contraintuitiva (NL) | SL | 0%/80% (art.: 13%/89%) | 0%/92% (art.: 20%/90%) | 0%/88% (art.: 12%/90%) | 2/2/2 | 0% 50% 100% |
| Contraintuitiva (troca T/F) | NL | 0%/90% (art.: 6%/72%) | 0%/90% (art.: 2%/69%) | 50%/92% (art.: 2%/79%) | 2/2/2 | 50% 50% 100% |
| Contraintuitiva (troca T/F) | SL | 50%/85% (art.: 19%/85%) | 50%/98% (art.: 14%/87%) | 50%/92% (art.: 12%/89%) | 2/2/2 | 0% 0% 0% |

## Tabela 2 (inicialização comprimida, prerun≤3) — parsing estrito (upstream)

| Língua | 2-shot | 5-shot | n |
|---|---|---|---|
| NL | 100%/100% (art.: 46%/95%) | 100%/100% (art.: 60%/97%) | 2/2 |
| SL | 0%/48% (art.: 48%/95%) | 50%/52% (art.: 54%/97%) | 2/2 |

## Tabela 2 (inicialização comprimida, prerun≤3) — parsing leniente

| Língua | 2-shot | 5-shot | n |
|---|---|---|---|
| NL | 100%/100% (art.: 46%/95%) | 100%/100% (art.: 60%/97%) | 2/2 |
| SL | 0%/90% (art.: 48%/95%) | 100%/100% (art.: 54%/97%) | 2/2 |


Maior prompt observado: 2829 tokens (+1024 de max_tokens, limite 8192).
