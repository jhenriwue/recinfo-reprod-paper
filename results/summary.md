# Resumo da reprodução

(em construção — preenchido ao longo das Fases A e B)

## Fase A — Reavaliação com as respostas originais: inviável

O artigo (Seção 1) afirma liberar "all prompts and API responses from ChatGPT" no
repositório oficial. **Esses dados nunca foram publicados**: no commit mais recente
do upstream (`1d70d79`, README seção "Prompt-Responses Data") consta apenas
*"Under preparation"*, e não há releases, issues ou forks com os dados
(verificado em 2026-12-08). A reavaliação direta de State-EM/Step-EM sobre as
respostas originais é portanto impossível.

**Substituição acordada**: validação da cadeia de parsing/métricas, reusando o
código do upstream verbatim (`SitTest/utils.py`):

- Exemplo 4 do artigo reproduzido: State-EM 75%, Step-EM 0 ✓
- Auto-verificação em 66 amostras × 22 configurações: ground truth reconstruído
  do texto do prompt == gt do gerador, e gt como resposta ⇒ Step-EM = 1 ✓
- Casos contraintuitivos (valores invertidos), não-parseáveis e nº de estados
  divergente cobertos por testes (`tests/test_metrics.py`).

Nota: o fallback por regex do upstream (`extract_logic_functor_for_box_and_keys`)
tem um bug de regex gulosa que atribui o funtor de caixa também às chaves; o
upstream não o aciona porque usa o `env` picklado. Nós gravamos os metadados
equivalentes no JSONL.

## Fase B — Re-execução local

### Comparabilidade com o artigo

Os números do ChatGPT no artigo vêm do **parsing estrito** do upstream (só a
primeira linha da resposta, Apêndice D). A comparação direta é, portanto,
**qwen-estrito vs artigo**; o parsing leniente (quebras de linha colapsadas,
ecos da pergunta ignorados) é **análise complementar de conteúdo**, que mede
rastreamento de estado separadamente da conformidade de formato. As conclusões
principais da reprodução são qualitativas: degradação com o nº de passos,
ganho com inicialização comprimida e queda com instruções contraintuitivas —
todas observadas também no qwen2.5-7b (ver `results/qwen2.5-7b-8k/tables.md`
e `results/figures/`).

### qwen2.5:7b-instruct (`qwen2.5-7b-8k`)

Rodada completa das Tabelas 1 e 2 (1100 chamadas) e sondagem intermediária da
Figura 2 em todas as amostras (1360 chamadas). Resultados em
`results/qwen2.5-7b-8k/` e `results/figures/`.

### llama3.1:8b (`llama3.1-8b-8k`): só dry-run — achado qualitativo

No dry-run (2 amostras × 22 configs, 44 chamadas), o llama3.1:8b **não cumpre
o formato do protocolo**: em vez de responder apenas o estado final, narra o
estado após cada passo ("After Step-1, the state becomes: …"), um
chain-of-thought não previsto pelo protocolo, com espaços em volta do `=`.
Números do dry-run:

- 100% das respostas multilinha; 50% (22/44) truncadas no teto de 1024 tokens
  (média de 809 tokens de saída; 12,7 s/chamada vs 3,4 s do qwen);
- parsing estrito: 0% parseável (Step-EM 0%); leniente: 16% parseável
  (Step-EM 9%) — a enumeração repetida de todos os passos gera estados
  duplicados conflitantes, não parseáveis por definição (asserção do upstream).

A rodada completa foi descartada: as células seriam quase todas 0% com NP
alto, medindo conformidade de formato, não rastreamento de estado. Não foi
criado parser de "última enumeração" porque isso mudaria a tarefa avaliada.
Dados brutos do dry-run em `results/llama3.1-8b-8k/raw/`.

### qwen2.5:3b (`qwen2.5-3b-8k`)

Rodada completa das Tabelas 1 e 2 (1100 chamadas, 2,6 s/chamada) e sondagem da
Figura 2 em todas as amostras (1360 chamadas). Diferente do llama3.1:8b, segue
o protocolo (responde a enumeração pedida, um estado por linha): multilinha
~90%, mas NP leniente baixo. Resultados em `results/qwen2.5-3b-8k/`.

### Tabela única — artigo vs modelos locais

Células: Step-EM/State-EM em %. Artigo = ChatGPT com parsing estrito (comparação direta é com as colunas 'estrito'; o leniente é análise complementar de conteúdo).

#### Tabela 1

| Instrução | Língua | shots | artigo | 7b estrito | 7b leniente | 3b estrito | 3b leniente |
|---|---|---|---|---|---|---|---|
| Normal | NL | 2 | 22/92 | 40/90 | 46/96 | 0/9 | 8/88 |
| Normal | NL | 3 | 34/93 | 50/92 | 54/97 | 0/16 | 10/91 |
| Normal | NL | 5 | 36/95 | 52/91 | 58/97 | 0/17 | 22/95 |
| Normal | SL | 2 | 19/92 | 16/63 | 20/92 | 0/11 | 2/60 |
| Normal | SL | 3 | 22/93 | 20/74 | 30/95 | 4/18 | 8/82 |
| Normal | SL | 5 | 52/96 | 24/78 | 48/96 | 0/12 | 10/77 |
| CF (NL) | NL | 2 | 10/77 | 18/88 | 18/91 | 0/5 | 0/62 |
| CF (NL) | NL | 3 | 6/75 | 10/89 | 10/90 | 0/11 | 0/61 |
| CF (NL) | NL | 5 | 0/84 | 36/92 | 36/86 | 0/15 | 0/69 |
| CF (NL) | SL | 2 | 13/89 | 10/67 | 16/90 | 0/5 | 0/44 |
| CF (NL) | SL | 3 | 20/90 | 10/74 | 18/91 | 0/7 | 0/50 |
| CF (NL) | SL | 5 | 12/90 | 10/68 | 18/91 | 0/9 | 0/55 |
| CF (T/F) | NL | 2 | 6/72 | 4/85 | 4/83 | 0/7 | 0/48 |
| CF (T/F) | NL | 3 | 2/69 | 12/85 | 14/86 | 0/9 | 0/65 |
| CF (T/F) | NL | 5 | 2/79 | 20/79 | 16/73 | 0/13 | 0/66 |
| CF (T/F) | SL | 2 | 19/85 | 14/79 | 14/90 | 0/10 | 0/45 |
| CF (T/F) | SL | 3 | 14/87 | 20/81 | 22/92 | 0/10 | 0/52 |
| CF (T/F) | SL | 5 | 12/89 | 22/77 | 34/94 | 0/7 | 2/55 |

#### Tabela 2 (inicialização comprimida, prerun≤3)

| Instrução | Língua | shots | artigo | 7b estrito | 7b leniente | 3b estrito | 3b leniente |
|---|---|---|---|---|---|---|---|
| Normal | NL | 2 | 46/95 | 60/84 | 74/99 | 2/19 | 26/92 |
| Normal | NL | 5 | 60/97 | 74/84 | 88/99 | 4/12 | 66/98 |
| Normal | SL | 2 | 48/95 | 46/81 | 58/96 | 0/10 | 0/67 |
| Normal | SL | 5 | 54/97 | 50/67 | 76/98 | 0/9 | 12/72 |

#### Taxas por célula: NP estrito/NP leniente/multilinha (%)

| Instrução | Língua | shots | 7b | 3b |
|---|---|---|---|---|
| Normal | NL | 2 | 0/0/6 | 0/0/100 |
| Normal | NL | 3 | 0/0/6 | 0/0/90 |
| Normal | NL | 5 | 0/0/8 | 4/0/88 |
| Normal | SL | 2 | 0/0/36 | 44/16/90 |
| Normal | SL | 3 | 0/0/28 | 16/2/88 |
| Normal | SL | 5 | 0/0/36 | 66/10/94 |
| CF (NL) | NL | 2 | 0/0/6 | 4/0/98 |
| CF (NL) | NL | 3 | 0/0/4 | 2/0/94 |
| CF (NL) | NL | 5 | 0/10/26 | 14/4/86 |
| CF (NL) | SL | 2 | 0/0/30 | 68/30/94 |
| CF (NL) | SL | 3 | 0/0/26 | 48/20/94 |
| CF (NL) | SL | 5 | 0/2/64 | 58/24/94 |
| CF (T/F) | NL | 2 | 0/6/22 | 0/4/96 |
| CF (T/F) | NL | 3 | 0/4/22 | 0/0/96 |
| CF (T/F) | NL | 5 | 0/20/60 | 10/4/86 |
| CF (T/F) | SL | 2 | 0/0/14 | 32/20/90 |
| CF (T/F) | SL | 3 | 2/0/20 | 34/10/96 |
| CF (T/F) | SL | 5 | 2/0/44 | 68/16/96 |
| Normal prerun | NL | 2 | 0/0/16 | 0/0/88 |
| Normal prerun | NL | 5 | 0/0/16 | 0/0/94 |
| Normal prerun | SL | 2 | 0/0/20 | 36/8/96 |
| Normal prerun | SL | 5 | 0/0/42 | 56/16/98 |


Leitura da consolidação:

- **Escala**: o 3b despenca em relação ao 7b em todas as células — Step-EM
  estrito ≈ 0 (formato multilinha + parsing de 1ª linha) e, mesmo no leniente,
  Step-EM fica ≤ 26% nas células normais e ~0% nas contraintuitivas; o NP
  estrito chega a 68% nas células SL.
- **Padrões qualitativos do artigo preservados nos dois modelos (leniente)**:
  degradação com o nº de passos (Figura 2), ganho grande com inicialização
  comprimida (Tabela 2 vs Tabela 1) e queda forte com instruções
  contraintuitivas (Step-EM → ~0 no 3b; queda também no 7b).
- Figuras comparativas 3b vs 7b (Step-EM e State-EM por passo, parsing
  leniente, todas as amostras): `results/figures/fig2_compare_2shot.png` e
  `fig2_compare_5shot.png`; por modelo, `fig2_<modelo>_*.png`.
