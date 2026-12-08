# Tabelas — qwen2.5-7b-8k

Formato: Step-EM/State-EM local (art.: valores do artigo p/ ChatGPT).
NP = taxa de respostas não parseáveis (contam 0 nas métricas).
Estrito = parser do upstream (só a 1ª linha da resposta, Apêndice D);
leniente = quebras de linha colapsadas antes do parsing.

## Tabela 1 — parsing estrito (upstream)

| Instrução | Língua | 2-shot | 3-shot | 5-shot | n | multilinha |
|---|---|---|---|---|---|---|
| Normal | NL | 40%/90% (art.: 22%/92%) | 50%/92% (art.: 34%/93%) | 52%/91% (art.: 36%/95%) | 50/50/50 | 6% 6% 8% |
| Normal | SL | 16%/63% (art.: 19%/92%) | 20%/74% (art.: 22%/93%) | 24%/78% (art.: 52%/96%) | 50/50/50 | 36% 28% 36% |
| Contraintuitiva (NL) | NL | 18%/88% (art.: 10%/77%) | 10%/89% (art.: 6%/75%) | 36%/92% (art.: 0%/84%) | 50/50/50 | 6% 4% 26% |
| Contraintuitiva (NL) | SL | 10%/67% (art.: 13%/89%) | 10%/74% (art.: 20%/90%) | 10%/68% (art.: 12%/90%) | 50/50/50 | 30% 26% 64% |
| Contraintuitiva (troca T/F) | NL | 4%/85% (art.: 6%/72%) | 12%/85% (art.: 2%/69%) | 20%/79% (art.: 2%/79%) | 50/50/50 | 22% 22% 60% |
| Contraintuitiva (troca T/F) | SL | 14%/79% (art.: 19%/85%) | 20%/81% (art.: 14%/87%) [NP 2%] | 22%/77% (art.: 12%/89%) [NP 2%] | 50/50/50 | 14% 20% 44% |

## Tabela 1 — parsing leniente

| Instrução | Língua | 2-shot | 3-shot | 5-shot | n | multilinha |
|---|---|---|---|---|---|---|
| Normal | NL | 46%/96% (art.: 22%/92%) | 54%/97% (art.: 34%/93%) | 58%/97% (art.: 36%/95%) | 50/50/50 | 6% 6% 8% |
| Normal | SL | 20%/92% (art.: 19%/92%) | 30%/95% (art.: 22%/93%) | 48%/96% (art.: 52%/96%) | 50/50/50 | 36% 28% 36% |
| Contraintuitiva (NL) | NL | 18%/91% (art.: 10%/77%) | 10%/90% (art.: 6%/75%) | 36%/86% (art.: 0%/84%) [NP 10%] | 50/50/50 | 6% 4% 26% |
| Contraintuitiva (NL) | SL | 16%/90% (art.: 13%/89%) | 18%/91% (art.: 20%/90%) | 18%/91% (art.: 12%/90%) [NP 2%] | 50/50/50 | 30% 26% 64% |
| Contraintuitiva (troca T/F) | NL | 4%/83% (art.: 6%/72%) [NP 6%] | 14%/86% (art.: 2%/69%) [NP 4%] | 16%/73% (art.: 2%/79%) [NP 20%] | 50/50/50 | 22% 22% 60% |
| Contraintuitiva (troca T/F) | SL | 14%/90% (art.: 19%/85%) | 22%/92% (art.: 14%/87%) | 34%/94% (art.: 12%/89%) | 50/50/50 | 14% 20% 44% |

## Tabela 2 (inicialização comprimida, prerun≤3) — parsing estrito (upstream)

| Língua | 2-shot | 5-shot | n |
|---|---|---|---|
| NL | 60%/84% (art.: 46%/95%) | 74%/84% (art.: 60%/97%) | 50/50 |
| SL | 46%/81% (art.: 48%/95%) | 50%/67% (art.: 54%/97%) | 50/50 |

## Tabela 2 (inicialização comprimida, prerun≤3) — parsing leniente

| Língua | 2-shot | 5-shot | n |
|---|---|---|---|
| NL | 74%/99% (art.: 46%/95%) | 88%/99% (art.: 60%/97%) | 50/50 |
| SL | 58%/96% (art.: 48%/95%) | 76%/98% (art.: 54%/97%) | 50/50 |


Maior prompt observado: 3782 tokens (+1024 de max_tokens, limite 8192).
