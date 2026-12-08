"""Run the SituationalTesting experiments against a local Ollama model.

Every prompt/response is appended to results/<model>/raw/<exp_name>.jsonl.
Resume: sample_ids already present in the JSONL are skipped, and each sample's
randomness depends only on (exp_name, sample_id), so resumption is exact.

Usage:
  python -m src.run_local --model qwen2.5-7b-8k [--table 1|2|all] [--limit N]
"""
import argparse
import json
import os
import time

from tqdm import tqdm

from .client import LocalChat
from .generate import RunContext, TABLE1_CONFIGS, TABLE2_CONFIGS


def load_done(path):
    done = set()
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    done.add(json.loads(line)["sample_id"])
                except json.JSONDecodeError:
                    pass
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--table", default="all", choices=["1", "2", "all"])
    ap.add_argument("--limit", type=int, default=None,
                    help="samples per config (dry-run); default = full 50")
    ap.add_argument("--base-url", default="http://localhost:11434/v1")
    args = ap.parse_args()

    configs = []
    if args.table in ("1", "all"):
        configs += TABLE1_CONFIGS
    if args.table in ("2", "all"):
        configs += TABLE2_CONFIGS

    chat = LocalChat(args.model, base_url=args.base_url)
    raw_dir = os.path.join("results", args.model, "raw")
    os.makedirs(raw_dir, exist_ok=True)

    durations = []
    total_new = 0
    for cfg in configs:
        n = args.limit or cfg.all_sample_num
        out_path = os.path.join(raw_dir, f"{cfg.exp_name}.jsonl")
        done = load_done(out_path)
        todo = [i for i in range(n) if i not in done]
        if not todo:
            continue
        ctx = RunContext(cfg)
        with open(out_path, "a") as out:
            for sample_id in tqdm(todo, desc=cfg.exp_name, unit="call"):
                sample = ctx.generate_sample(sample_id)
                result = chat.send(sample["workload"], seed=sample["seed"])
                rec = {**sample, **result, "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                out.flush()
                durations.append(result["duration_s"])
                total_new += 1

    if durations:
        print(f"\ncalls made: {total_new}")
        print(f"avg duration per call: {sum(durations)/len(durations):.2f}s")
        print(f"min/max: {min(durations):.2f}s / {max(durations):.2f}s")
    else:
        print("nothing to do (all cached)")


if __name__ == "__main__":
    main()
