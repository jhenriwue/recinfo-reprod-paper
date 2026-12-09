# recinfo-reprod-paper

Reprodução de "Can You Follow Me? Testing Situational Understanding in ChatGPT"
(Yang & Ettinger, EMNLP 2023) com modelos locais servidos pelo Ollama.

- Artigo: `paper/yang-ettinger-2023.pdf` (https://aclanthology.org/2023.emnlp-main.394.pdf)
- Código oficial: https://github.com/yangalan123/SituationalTesting
  - clonado em `./upstream` (ignorado no git), commit `1d70d799632785f1e74b2e2432ff9b8d3bd6ee05`
- Ambiente: conda `situational-repro` (`environment.yml`, python 3.10)
- Modelos (derivados com `num_ctx 8192`, pois o endpoint `/v1` do Ollama ignora
  `options.num_ctx`):
  - `qwen2.5-7b-8k` ← qwen2.5:7b-instruct (`ollama/Modelfile.qwen8k`)
  - `qwen2.5-3b-8k` ← qwen2.5:3b (`ollama/Modelfile.qwen3b8k`)
  - `llama3.1-8b-8k` ← llama3.1:8b (`ollama/Modelfile.llama8k`) — só dry-run;
    não segue o formato do protocolo (ver `results/summary.md`)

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

## Como reproduzir cada tabela e figura

Pré-requisitos: Ollama ativo e os modelos derivados criados
(`ollama create <nome> -f ollama/Modelfile.<x>`).

```bash
conda activate situational-repro
python -m tests.test_metrics   # Fase A: valida a cadeia de parsing/métricas
```

**Tabelas 1 e 2** (gera `results/<modelo>/raw/*.jsonl` com cache/retomada e
depois `results/<modelo>/tables.md`, nas variantes estrita e leniente):

```bash
python -m src.run_local --model qwen2.5-7b-8k
python -m src.eval_results --model qwen2.5-7b-8k
```

```bash
python -m src.run_local --model qwen2.5-3b-8k
python -m src.eval_results --model qwen2.5-3b-8k
```

(`--limit 2` em `run_local` faz o dry-run de 2 amostras por config.)

**Figura 2** (sondagem intermediária em todas as amostras; gera
`results/<modelo>/probe/*.jsonl` e 8 PNGs por modelo em `results/figures/`,
{2,5}-shot × {todas, só erro final} × {estrito, leniente}):

```bash
python -m src.probe_intermediate --model qwen2.5-7b-8k
python -m src.make_figures --model qwen2.5-7b-8k
```

```bash
python -m src.probe_intermediate --model qwen2.5-3b-8k
python -m src.make_figures --model qwen2.5-3b-8k
```

**Consolidação** (tabela única artigo vs modelos para o `results/summary.md` e
figuras comparativas `results/figures/fig2_compare_{2,5}shot.png`):

```bash
python -m src.compare_models --models qwen2.5-7b-8k qwen2.5-3b-8k
```
