"""Compile Tables 1 and 2 from results/<model>/raw/*.jsonl.

Outputs results/<model>/tables.md with paper values side by side and the
per-config non-parseable rate reported separately from accuracy.

Usage: python -m src.eval_results --model qwen2.5-7b-8k
"""
import argparse
import glob
import json
import os

from .metrics import score_sample

# Paper values as (step_em %, state_em %)
PAPER_TABLE1 = {
    ("", False): {2: (22, 92), 3: (34, 93), 5: (36, 95)},
    ("", True): {2: (19, 92), 3: (22, 93), 5: (52, 96)},
    ("_cf_nl", False): {2: (10, 77), 3: (6, 75), 5: (0, 84)},
    ("_cf_nl", True): {2: (13, 89), 3: (20, 90), 5: (12, 90)},
    ("_cf_logic", False): {2: (6, 72), 3: (2, 69), 5: (2, 79)},
    ("_cf_logic", True): {2: (19, 85), 3: (14, 87), 5: (12, 89)},
}
PAPER_TABLE2 = {  # compressed initialization (prerun_3)
    False: {2: (46, 95), 5: (60, 97)},
    True: {2: (48, 95), 5: (54, 97)},
}


def config_name(shots, irreg, suffix="", prerun=False):
    lang = "_irreg_func_irreg_arg" if irreg else "_NL_func_NL_arg"
    return (f"50sample_10boxes{lang}_{shots}shot_init{suffix}"
            f"{'_prerun_3' if prerun else ''}")


def eval_config(raw_dir, name):
    path = os.path.join(raw_dir, f"{name}.jsonl")
    if not os.path.exists(path):
        return None
    reverse = "_cf_" in name
    n = step_sum = state_sum = parse_sum = 0
    l_step_sum = l_state_sum = l_parse_sum = 0.0
    multiline = 0
    prompt_tokens_max = 0
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        rec = json.loads(line)
        text = rec["response_text"]
        step_em, state_em, parseable = score_sample(rec["gt_answer"], text, reverse)
        l_step, l_state, l_parse = score_sample(
            rec["gt_answer"], text, reverse, collapse_newlines=True)
        n += 1
        step_sum += step_em
        state_sum += state_em
        parse_sum += parseable
        l_step_sum += l_step
        l_state_sum += l_state
        l_parse_sum += l_parse
        multiline += 1 if "\n" in text.strip() else 0
        prompt_tokens_max = max(prompt_tokens_max, rec.get("prompt_tokens", 0))
    if n == 0:
        return None
    return {
        "n": n,
        "step_em": 100 * step_sum / n,
        "state_em": 100 * state_sum / n,
        "nonparseable": 100 * (n - parse_sum) / n,
        "l_step_em": 100 * l_step_sum / n,
        "l_state_em": 100 * l_state_sum / n,
        "l_nonparseable": 100 * (n - l_parse_sum) / n,
        "multiline": 100 * multiline / n,
        "max_prompt_tokens": prompt_tokens_max,
    }


def fmt(r, paper, lenient=False):
    if r is None:
        return "—"
    k = ("l_step_em", "l_state_em", "l_nonparseable") if lenient else \
        ("step_em", "state_em", "nonparseable")
    out = f"{r[k[0]]:.0f}%/{r[k[1]]:.0f}%"
    if paper:
        out += f" (art.: {paper[0]}%/{paper[1]}%)"
    if r[k[2]] > 0:
        out += f" [NP {r[k[2]]:.0f}%]"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    args = ap.parse_args()
    raw_dir = os.path.join("results", args.model, "raw")
    lines = [f"# Tabelas — {args.model}", "",
             "Formato: Step-EM/State-EM local (art.: valores do artigo p/ ChatGPT).",
             "NP = taxa de respostas não parseáveis (contam 0 nas métricas).",
             "Estrito = parser do upstream (só a 1ª linha da resposta, Apêndice D);",
             "leniente = quebras de linha colapsadas antes do parsing.", ""]

    suffix_label = {"": "Normal", "_cf_nl": "Contraintuitiva (NL)",
                    "_cf_logic": "Contraintuitiva (troca T/F)"}
    for lenient in [False, True]:
        lines += [f"## Tabela 1 — parsing {'leniente' if lenient else 'estrito (upstream)'}",
                  "", "| Instrução | Língua | 2-shot | 3-shot | 5-shot | n | multilinha |",
                  "|---|---|---|---|---|---|---|"]
        for suffix in ["", "_cf_nl", "_cf_logic"]:
            for irreg in [False, True]:
                row = [suffix_label[suffix], "SL" if irreg else "NL"]
                ns, mls = [], []
                for shots in [2, 3, 5]:
                    r = eval_config(raw_dir, config_name(shots, irreg, suffix))
                    row.append(fmt(r, PAPER_TABLE1[(suffix, irreg)][shots], lenient))
                    ns.append(str(r["n"]) if r else "0")
                    mls.append(f"{r['multiline']:.0f}%" if r else "—")
                lines.append("| " + " | ".join(row + ["/".join(ns), " ".join(mls)]) + " |")
        lines.append("")

    for lenient in [False, True]:
        lines += [f"## Tabela 2 (inicialização comprimida, prerun≤3) — parsing "
                  f"{'leniente' if lenient else 'estrito (upstream)'}",
                  "", "| Língua | 2-shot | 5-shot | n |", "|---|---|---|---|"]
        for irreg in [False, True]:
            row = ["SL" if irreg else "NL"]
            ns = []
            for shots in [2, 5]:
                r = eval_config(raw_dir, config_name(shots, irreg, prerun=True))
                row.append(fmt(r, PAPER_TABLE2[irreg][shots], lenient))
                ns.append(str(r["n"]) if r else "0")
            lines.append("| " + " | ".join(row + ["/".join(ns)]) + " |")
        lines.append("")

    # context safety report
    max_pt = 0
    for f in glob.glob(os.path.join(raw_dir, "*.jsonl")):
        for line in open(f):
            if line.strip():
                max_pt = max(max_pt, json.loads(line).get("prompt_tokens", 0))
    lines += ["", f"Maior prompt observado: {max_pt} tokens "
              f"(+1024 de max_tokens, limite 8192)."]

    out_path = os.path.join("results", args.model, "tables.md")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nwritten to {out_path}")


if __name__ == "__main__":
    main()
