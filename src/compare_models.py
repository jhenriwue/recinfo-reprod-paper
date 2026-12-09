"""Consolidation across models: unified tables + 3b-vs-7b probing figure.

1. Prints (and optionally writes) a markdown section with one row per cell of
   Tables 1 and 2: paper (ChatGPT, strict parsing) | each model under strict
   and lenient parsing, plus per-cell NP and multiline rates.
2. Plots results/figures/fig2_compare_{2,5}shot.png: Step-EM and State-EM per
   step (lenient parsing, all samples) for the models given.

Usage: python -m src.compare_models --models qwen2.5-7b-8k qwen2.5-3b-8k
"""
import argparse
import json
import os
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .eval_results import PAPER_TABLE1, PAPER_TABLE2, config_name, eval_config
from .make_figures import LANGS, load_jsonl
from .metrics import score_sample

SUFFIX_LABEL = {"": "Normal", "_cf_nl": "CF (NL)", "_cf_logic": "CF (T/F)"}


def cell(r, lenient):
    if r is None:
        return "—"
    k = ("l_step_em", "l_state_em") if lenient else ("step_em", "state_em")
    return f"{r[k[0]]:.0f}/{r[k[1]]:.0f}"


def rates(r):
    if r is None:
        return "—"
    return (f"{r['nonparseable']:.0f}/{r['l_nonparseable']:.0f}"
            f"/{r['multiline']:.0f}")


def tables_section(models):
    lines = ["### Tabela única — artigo vs modelos locais", "",
             "Células: Step-EM/State-EM em %. Artigo = ChatGPT com parsing "
             "estrito (comparação direta é com as colunas 'estrito'; o "
             "leniente é análise complementar de conteúdo).", ""]
    mcols = []
    for m in models:
        short = m.replace("qwen2.5-", "").replace("-8k", "")
        mcols += [f"{short} estrito", f"{short} leniente"]
    header = "| Instrução | Língua | shots | artigo | " + " | ".join(mcols) + " |"
    sep = "|" + "---|" * (4 + len(mcols))

    lines += ["#### Tabela 1", "", header, sep]
    cache = {m: {} for m in models}
    for suffix in ["", "_cf_nl", "_cf_logic"]:
        for irreg in [False, True]:
            for shots in [2, 3, 5]:
                paper = PAPER_TABLE1[(suffix, irreg)][shots]
                row = [SUFFIX_LABEL[suffix], "SL" if irreg else "NL", str(shots),
                       f"{paper[0]}/{paper[1]}"]
                for m in models:
                    name = config_name(shots, irreg, suffix)
                    r = cache[m].setdefault(
                        name, eval_config(os.path.join("results", m, "raw"), name))
                    row += [cell(r, False), cell(r, True)]
                lines.append("| " + " | ".join(row) + " |")
    lines += ["", "#### Tabela 2 (inicialização comprimida, prerun≤3)", "",
              header, sep]
    for irreg in [False, True]:
        for shots in [2, 5]:
            paper = PAPER_TABLE2[irreg][shots]
            row = ["Normal", "SL" if irreg else "NL", str(shots),
                   f"{paper[0]}/{paper[1]}"]
            for m in models:
                name = config_name(shots, irreg, prerun=True)
                r = cache[m].setdefault(
                    name, eval_config(os.path.join("results", m, "raw"), name))
                row += [cell(r, False), cell(r, True)]
            lines.append("| " + " | ".join(row) + " |")

    lines += ["", "#### Taxas por célula: NP estrito/NP leniente/multilinha (%)",
              "", "| Instrução | Língua | shots | " +
              " | ".join(m.replace("qwen2.5-", "").replace("-8k", "")
                         for m in models) + " |",
              "|" + "---|" * (3 + len(models))]
    for suffix in ["", "_cf_nl", "_cf_logic"]:
        for irreg in [False, True]:
            for shots in [2, 3, 5]:
                row = [SUFFIX_LABEL[suffix], "SL" if irreg else "NL", str(shots)]
                for m in models:
                    row.append(rates(cache[m][config_name(shots, irreg, suffix)]))
                lines.append("| " + " | ".join(row) + " |")
    for irreg in [False, True]:
        for shots in [2, 5]:
            row = ["Normal prerun", "SL" if irreg else "NL", str(shots)]
            for m in models:
                row.append(rates(cache[m][config_name(shots, irreg, prerun=True)]))
            lines.append("| " + " | ".join(row) + " |")
    lines.append("")
    return lines


def probe_curves(model, exp_name):
    recs = load_jsonl(os.path.join("results", model, "probe", f"{exp_name}.jsonl"))
    by_step = defaultdict(lambda: ([], []))
    for rec in recs:
        step_em, state_em, _ = score_sample(
            rec["gt_answer"], rec["response_text"], False, collapse_newlines=True)
        by_step[rec["step"]][0].append(step_em)
        by_step[rec["step"]][1].append(state_em)
    xs = sorted(by_step)
    return (xs, [np.mean(by_step[x][0]) for x in xs],
            [np.mean(by_step[x][1]) for x in xs])


def compare_figure(models, shots):
    styles = ["-", "--"]
    colors = {"NL": "#FA26A0", "SL": "#2FF3E0"}
    plt.figure(figsize=(8, 5))
    plotted = False
    for mi, model in enumerate(models):
        short = model.replace("qwen2.5-", "").replace("-8k", "")
        for lang_key, lang in LANGS.items():
            exp_name = f"50sample_10boxes_{lang_key}_{shots}shot_init"
            xs, step_m, state_m = probe_curves(model, exp_name)
            if not xs:
                continue
            plotted = True
            plt.plot(xs, step_m, styles[mi % 2], color=colors[lang], marker="o",
                     label=f"Step-EM {lang} ({short})")
            plt.plot(xs, state_m, styles[mi % 2], color=colors[lang], marker="^",
                     alpha=0.5, label=f"State-EM {lang} ({short})")
    if not plotted:
        plt.close()
        return None
    plt.axvline(x=shots - 1, color="purple", linestyle=":")
    plt.title(f"Sondagem intermediária ({shots}-shot, leniente, todas as amostras)")
    plt.xlabel("Steps")
    plt.ylabel("Acc")
    plt.ylim(-0.05, 1.05)
    plt.legend(fontsize=7)
    plt.tight_layout()
    out = os.path.join("results", "figures", f"fig2_compare_{shots}shot.png")
    plt.savefig(out, dpi=150)
    plt.close()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--out", default=None, help="write markdown section here")
    args = ap.parse_args()
    lines = tables_section(args.models)
    print("\n".join(lines))
    if args.out:
        with open(args.out, "w") as f:
            f.write("\n".join(lines) + "\n")
        print(f"written {args.out}")
    for shots in [2, 5]:
        out = compare_figure(args.models, shots)
        if out:
            print("written", out)


if __name__ == "__main__":
    main()
