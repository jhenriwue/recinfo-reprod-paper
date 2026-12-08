"""Intermediate State Probing (Figure 2), ported from upstream
InteractiveDebugging_mp.py with two agreed deviations:

- probes ALL samples, not only those whose final answer was wrong (the
  upstream code gates probing on final failure; the paper's description
  does not). The error-only subset is reconstructed at analysis time.
- sequential calls with per-(sample, step) derived seeds and JSONL cache.

Configs: normal instruction, NL and SL, 2-shot and 5-shot (as in Figure 2).

Usage: python -m src.probe_intermediate --model qwen2.5-7b-8k [--limit N]
"""
import argparse
import json
import os
import time

from tqdm import tqdm

from . import shim  # noqa: F401
from SitTest.utils import compose_answer_from_status
from .client import LocalChat
from .generate import derive_seed
from .reconstruct import walk_states

FIG2_CONFIGS = [
    f"50sample_10boxes_{lang}_{shots}shot_init"
    for lang in ["NL_func_NL_arg", "irreg_func_irreg_arg"]
    for shots in [2, 5]
]


def load_raw(raw_path):
    recs = []
    with open(raw_path) as f:
        for line in f:
            if line.strip():
                recs.append(json.loads(line))
    return recs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--limit", type=int, default=None, help="samples per config")
    ap.add_argument("--base-url", default="http://localhost:11434/v1")
    args = ap.parse_args()

    chat = LocalChat(args.model, base_url=args.base_url)
    raw_dir = os.path.join("results", args.model, "raw")
    probe_dir = os.path.join("results", args.model, "probe")
    os.makedirs(probe_dir, exist_ok=True)

    durations = []
    for exp_name in FIG2_CONFIGS:
        raw_path = os.path.join(raw_dir, f"{exp_name}.jsonl")
        if not os.path.exists(raw_path):
            print(f"skip {exp_name}: no raw file")
            continue
        recs = load_raw(raw_path)
        if args.limit:
            recs = [r for r in recs if r["sample_id"] < args.limit]
        out_path = os.path.join(probe_dir, f"{exp_name}.jsonl")
        done = set()
        if os.path.exists(out_path):
            with open(out_path) as f:
                for line in f:
                    if line.strip():
                        d = json.loads(line)
                        done.add((d["sample_id"], d["step"]))

        todo = []
        for rec in recs:
            m = rec["meta"]
            histories, prefixes, _ = walk_states(rec["workload"], False, meta=m)
            for step in range(1, len(histories)):
                if (rec["sample_id"], step) in done:
                    continue
                question = compose_answer_from_status(
                    histories[step], m["box_name"], m["key_name"],
                    m["num_boxes"], m["num_keys"], m["logic_functor"], is_answer=False)
                gt = compose_answer_from_status(
                    histories[step], m["box_name"], m["key_name"],
                    m["num_boxes"], m["num_keys"], m["logic_functor"]) + "."
                prompt = "\n".join([prefixes[step], f"Question: {question}", "Answer: "])
                todo.append((rec, step, prompt, gt))

        if not todo:
            continue
        with open(out_path, "a") as out:
            for rec, step, prompt, gt in tqdm(todo, desc=exp_name, unit="call"):
                seed = derive_seed(exp_name, rec["sample_id"], "probe", step)
                result = chat.send(prompt, seed=seed)
                out.write(json.dumps({
                    "config": exp_name,
                    "sample_id": rec["sample_id"],
                    "step": step,
                    "num_steps": rec["num_steps"],
                    "seed": seed,
                    "workload": prompt,
                    "gt_answer": gt,
                    "meta": rec["meta"],
                    **result,
                    "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                }, ensure_ascii=False) + "\n")
                out.flush()
                durations.append(result["duration_s"])

    if durations:
        print(f"\ncalls made: {len(durations)}")
        print(f"avg duration per call: {sum(durations)/len(durations):.2f}s")
    else:
        print("nothing to do (all cached)")


if __name__ == "__main__":
    main()
