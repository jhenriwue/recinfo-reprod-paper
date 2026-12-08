# recinfo-reprod-paper

Reprodução de "Can You Follow Me? Testing Situational Understanding in ChatGPT"
(Yang & Ettinger, EMNLP 2023) com modelos locais servidos pelo Ollama.

- Artigo: `paper/yang-ettinger-2023.pdf` (https://aclanthology.org/2023.emnlp-main.394.pdf)
- Código oficial: https://github.com/yangalan123/SituationalTesting
  - clonado em `./upstream` (ignorado no git), commit `1d70d799632785f1e74b2e2432ff9b8d3bd6ee05`
- Ambiente: conda `situational-repro` (`environment.yml`, python 3.10)
- Modelos: `qwen2.5-7b-8k` (derivado de qwen2.5:7b-instruct via `ollama/Modelfile.qwen8k`,
  `num_ctx 8192`); llama3.1:8b opcional, mesmo esquema.
