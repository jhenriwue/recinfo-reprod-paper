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

(pendente)
