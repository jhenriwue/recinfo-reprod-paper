"""Figure 2 (Intermediate State Probing) from results/<model>/probe/*.jsonl.

Eight PNGs in results/figures/: {2,5}-shot x {all samples | error-final
subset} x {strict | lenient} parsing. "Error-final subset" mirrors the
upstream code, which only probed samples whose final answer failed the full
state match (under the same parsing mode as the figure); "all" follows the
paper's description. Layout mirrors upstream merge_interactive_debugging_figure.py.

Usage: python -m src.make_figures --model qwen2.5-7b-8k
"""
import argparse
import json
import os
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .metrics import score_sample

LANGS = {"NL_func_NL_arg": "NL", "irreg_func_irreg_arg": "SL"}


def load_jsonl(path):
    out = []
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                if line.strip():
                    out.append(json.loads(line))
    return out


def final_failed(raw_dir, exp_name, lenient):
    """sample_ids whose original final answer missed the full state match."""
    failed = set()
    for rec in load_jsonl(os.path.join(raw_dir, f"{exp_name}.jsonl")):
        step_em, _, _ = score_sample(rec["gt_answer"], rec["response_text"],
                                     False, collapse_newlines=lenient)
        if step_em < 1:
            failed.add(rec["sample_id"])
    return failed


def curves(probe_recs, lenient, keep_ids=None):
    by_step = defaultdict(lambda: ([], []))  # step -> (step_em list, state_em list)
    for rec in probe_recs:
        if keep_ids is not None and rec["sample_id"] not in keep_ids:
            continue
        step_em, state_em, _ = score_sample(rec["gt_answer"], rec["response_text"],
                                            False, collapse_newlines=lenient)
        by_step[rec["step"]][0].append(step_em)
        by_step[rec["step"]][1].append(state_em)
    xs = sorted(by_step)
    def agg(idx):
        return ([np.mean(by_step[x][idx]) for x in xs],
                [np.std(by_step[x][idx]) for x in xs])
    return xs, agg(0), agg(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    args = ap.parse_args()
    raw_dir = os.path.join("results", args.model, "raw")
    probe_dir = os.path.join("results", args.model, "probe")
    fig_dir = os.path.join("results", "figures")
    os.makedirs(fig_dir, exist_ok=True)

    colors = {("SL", "step"): "#2FF3E0", ("SL", "state"): "#F8D210",
              ("NL", "step"): "#FA26A0", ("NL", "state"): "#603F8B"}
    markers = {("SL", "step"): "*", ("SL", "state"): "^",
               ("NL", "step"): "o", ("NL", "state"): "s"}

    for shots in [2, 5]:
        for subset in ["all", "errors"]:
            for parsing in ["strict", "lenient"]:
                lenient = parsing == "lenient"
                plt.figure(figsize=(8, 5))
                plotted = False
                for lang_key, lang in LANGS.items():
                    exp_name = f"50sample_10boxes_{lang_key}_{shots}shot_init"
                    recs = load_jsonl(os.path.join(probe_dir, f"{exp_name}.jsonl"))
                    if not recs:
                        continue
                    keep = None
                    if subset == "errors":
                        keep = final_failed(raw_dir, exp_name, lenient)
                    xs, (step_m, step_s), (state_m, state_s) = curves(recs, lenient, keep)
                    if not xs:
                        continue
                    plotted = True
                    ls = "-" if lang == "SL" else ":"
                    plt.errorbar(xs, step_m, yerr=step_s, capsize=3, linestyle=ls,
                                 label=f"Step-EM ({lang})", color=colors[(lang, "step")],
                                 marker=markers[(lang, "step")])
                    plt.errorbar(xs, state_m, yerr=state_s, capsize=3, linestyle=ls,
                                 label=f"State-EM ({lang})", color=colors[(lang, "state")],
                                 marker=markers[(lang, "state")])
                if not plotted:
                    plt.close()
                    continue
                plt.axvline(x=shots - 1, color="purple", linestyle="--")
                plt.title(f"Intermediate State Probing ({shots}-shot, {args.model})\n"
                          f"{'todas as amostras' if subset == 'all' else 'amostras com erro no passo final'}"
                          f", parsing {parsing}")
                plt.xlabel("Steps")
                plt.ylabel("Acc")
                plt.ylim(-0.05, 1.05)
                plt.legend(fontsize=8)
                plt.tight_layout()
                out = os.path.join(
                    fig_dir, f"fig2_{args.model}_{shots}shot_{subset}_{parsing}.png")
                plt.savefig(out, dpi=150)
                plt.close()
                print("written", out)


if __name__ == "__main__":
    main()
