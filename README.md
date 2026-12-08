# recinfo-reprod-paper

Reprodução de "Can You Follow Me? Testing Situational Understanding in ChatGPT"
(Yang & Ettinger, EMNLP 2023) com modelos locais servidos pelo Ollama.

- Artigo: `paper/yang-ettinger-2023.pdf` (https://aclanthology.org/2023.emnlp-main.394.pdf)
- Código oficial: https://github.com/yangalan123/SituationalTesting
  - clonado em `./upstream` (ignorado no git), commit `1d70d799632785f1e74b2e2432ff9b8d3bd6ee05`
- Ambiente: conda `situational-repro` (`environment.yml`, python 3.10)
- Modelos: `qwen2.5-7b-8k` (derivado de qwen2.5:7b-instruct via `ollama/Modelfile.qwen8k`,
  `num_ctx 8192`); llama3.1:8b opcional, mesmo esquema.

## Convenções experimentais (seguem o código oficial, não só o texto do artigo)

- **"N-shot" = `with_init=True`**: o Step-0 (inicialização) conta como 1 shot;
  um "2-shot" tem Step-0 + 1 passo demonstrado com resposta. O nº total de passos
  é sorteado de U(N+1, 9).
- **Decodificação** (APIServer.py do upstream): `top_p=0.95`, `max_tokens=1024`,
  temperatura no padrão da API (1.0).
- **Linguagem sintética**: argumentos novos por amostra; funtores sorteados de um
  conjunto de 5 candidatos por configuração (comportamento do código; o artigo
  sugere conjunto novo por instância). Comprimentos ~ U(1, 9) (`range(1, 10)`).
- **Seed (divergência nossa, documentada)**: em vez da seed global única do
  upstream, cada amostra usa seed derivada de SHA-256(exp_name|sample_id) —
  reprodutível isoladamente e estável na retomada do cache.
- **Contexto**: sem tiktoken; a cada chamada registra-se `prompt_tokens` e a
  execução aborta se `prompt_tokens + max_tokens > 8192`.

## Como rodar

```bash
conda activate situational-repro
python -m tests.test_metrics                      # Fase A: valida parsing/métricas
python -m src.run_local --model qwen2.5-7b-8k --limit 2   # dry-run
python -m src.run_local --model qwen2.5-7b-8k     # rodada completa (Tabelas 1 e 2)
```
