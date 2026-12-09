# Tabelas — qwen2.5-3b-8k

Formato: Step-EM/State-EM local (art.: valores do artigo p/ ChatGPT).
NP = taxa de respostas não parseáveis (contam 0 nas métricas).
Estrito = parser do upstream (só a 1ª linha da resposta, Apêndice D);
leniente = quebras de linha colapsadas antes do parsing.

## Tabela 1 — parsing estrito (upstream)

| Instrução | Língua | 2-shot | 3-shot | 5-shot | n | multilinha |
|---|---|---|---|---|---|---|
| Normal | NL | 0%/9% (art.: 22%/92%) | 0%/16% (art.: 34%/93%) | 0%/17% (art.: 36%/95%) [NP 4%] | 50/50/50 | 100% 90% 88% |
| Normal | SL | 0%/11% (art.: 19%/92%) [NP 44%] | 4%/18% (art.: 22%/93%) [NP 16%] | 0%/12% (art.: 52%/96%) [NP 66%] | 50/50/50 | 90% 88% 94% |
| Contraintuitiva (NL) | NL | 0%/5% (art.: 10%/77%) [NP 4%] | 0%/11% (art.: 6%/75%) [NP 2%] | 0%/15% (art.: 0%/84%) [NP 14%] | 50/50/50 | 98% 94% 86% |
| Contraintuitiva (NL) | SL | 0%/5% (art.: 13%/89%) [NP 68%] | 0%/7% (art.: 20%/90%) [NP 48%] | 0%/9% (art.: 12%/90%) [NP 58%] | 50/50/50 | 94% 94% 94% |
| Contraintuitiva (troca T/F) | NL | 0%/7% (art.: 6%/72%) | 0%/9% (art.: 2%/69%) | 0%/13% (art.: 2%/79%) [NP 10%] | 50/50/50 | 96% 96% 86% |
| Contraintuitiva (troca T/F) | SL | 0%/10% (art.: 19%/85%) [NP 32%] | 0%/10% (art.: 14%/87%) [NP 34%] | 0%/7% (art.: 12%/89%) [NP 68%] | 50/50/50 | 90% 96% 96% |

## Tabela 1 — parsing leniente

| Instrução | Língua | 2-shot | 3-shot | 5-shot | n | multilinha |
|---|---|---|---|---|---|---|
| Normal | NL | 8%/88% (art.: 22%/92%) | 10%/91% (art.: 34%/93%) | 22%/95% (art.: 36%/95%) | 50/50/50 | 100% 90% 88% |
| Normal | SL | 2%/60% (art.: 19%/92%) [NP 16%] | 8%/82% (art.: 22%/93%) [NP 2%] | 10%/77% (art.: 52%/96%) [NP 10%] | 50/50/50 | 90% 88% 94% |
| Contraintuitiva (NL) | NL | 0%/62% (art.: 10%/77%) | 0%/61% (art.: 6%/75%) | 0%/69% (art.: 0%/84%) [NP 4%] | 50/50/50 | 98% 94% 86% |
| Contraintuitiva (NL) | SL | 0%/44% (art.: 13%/89%) [NP 30%] | 0%/50% (art.: 20%/90%) [NP 20%] | 0%/55% (art.: 12%/90%) [NP 24%] | 50/50/50 | 94% 94% 94% |
| Contraintuitiva (troca T/F) | NL | 0%/48% (art.: 6%/72%) [NP 4%] | 0%/65% (art.: 2%/69%) | 0%/66% (art.: 2%/79%) [NP 4%] | 50/50/50 | 96% 96% 86% |
| Contraintuitiva (troca T/F) | SL | 0%/45% (art.: 19%/85%) [NP 20%] | 0%/52% (art.: 14%/87%) [NP 10%] | 2%/55% (art.: 12%/89%) [NP 16%] | 50/50/50 | 90% 96% 96% |

## Tabela 2 (inicialização comprimida, prerun≤3) — parsing estrito (upstream)

| Língua | 2-shot | 5-shot | n |
|---|---|---|---|
| NL | 2%/19% (art.: 46%/95%) | 4%/12% (art.: 60%/97%) | 50/50 |
| SL | 0%/10% (art.: 48%/95%) [NP 36%] | 0%/9% (art.: 54%/97%) [NP 56%] | 50/50 |

## Tabela 2 (inicialização comprimida, prerun≤3) — parsing leniente

| Língua | 2-shot | 5-shot | n |
|---|---|---|---|
| NL | 26%/92% (art.: 46%/95%) | 66%/98% (art.: 60%/97%) | 50/50 |
| SL | 0%/67% (art.: 48%/95%) [NP 8%] | 12%/72% (art.: 54%/97%) [NP 16%] | 50/50 |


Maior prompt observado: 3782 tokens (+1024 de max_tokens, limite 8192).
