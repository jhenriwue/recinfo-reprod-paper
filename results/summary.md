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
