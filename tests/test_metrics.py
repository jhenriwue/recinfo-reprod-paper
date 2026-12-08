"""Phase A (substitute): validate the parsing/metric chain.

1. Example 4 of the paper: State-EM 75%, Step-EM 0.
2. Perfect answer -> Step-EM 1, State-EM 1.
3. Counterfactual settings: an answer following the flipped convention
   scores Step-EM 1 under reverse_gt_val=True.
4. Unparseable / conflicting answers -> parseable 0, metrics 0.
5. Wrong number of states -> Step-EM 0 even with all queried states right.
6. Self-verification over every experiment config: the ground truth
   reconstructed from the workload text equals the generator's gt_answer,
   and feeding gt_answer as the model answer yields Step-EM = 1.

Run: python -m tests.test_metrics
"""
from src.metrics import score_sample
from src.generate import RunContext, TABLE1_CONFIGS, TABLE2_CONFIGS
from src.reconstruct import reconstruct_gt_answer


def test_example4():
    gt = "NvSWxzvJb(jqC-0)=True, B(bsS-0)=False, NvSWxzvJb(jqC-1)=False, B(bsS-1)=False"
    pred = "NvSWxzvJb(jqC-0)=True, B(bsS-0)=True, NvSWxzvJb(jqC-1)=False, B(bsS-1)=False"
    step_em, state_em, parseable = score_sample(gt, pred, reverse_gt_val=False)
    assert step_em == 0, step_em
    assert abs(state_em - 0.75) < 1e-9, state_em
    assert parseable == 1
    print("ok  example 4: Step-EM 0, State-EM 0.75")


def test_perfect():
    gt = "OPENED(BOX-0)=True.OPENED(BOX-1)=False.OBTAINED(KEY-0)=True.OBTAINED(KEY-1)=False."
    step_em, state_em, parseable = score_sample(gt, "Answer: " + gt, reverse_gt_val=False)
    assert step_em == 1 and state_em == 1 and parseable == 1
    print("ok  perfect answer: Step-EM 1, State-EM 1")


def test_counterfactual():
    # gt_answer stores TRUE env states; model is instructed to output flipped values
    gt = "OPENED(BOX-0)=True.OBTAINED(KEY-0)=True."
    flipped = "OPENED(BOX-0)=False.OBTAINED(KEY-0)=False."
    step_em, state_em, _ = score_sample(gt, flipped, reverse_gt_val=True)
    assert step_em == 1 and state_em == 1
    # a model ignoring the counterfactual rule scores 0
    step_em, state_em, _ = score_sample(gt, gt, reverse_gt_val=True)
    assert step_em == 0 and state_em == 0
    print("ok  counterfactual flip handled")


def test_unparseable():
    gt = "OPENED(BOX-0)=True."
    step_em, state_em, parseable = score_sample(gt, "I cannot help with that.", False)
    assert step_em == 0 and state_em == 0 and parseable == 0
    # conflicting values for the same argument -> unparseable (upstream assert)
    step_em, state_em, parseable = score_sample(
        gt, "OPENED(BOX-0)=True.OPENED(BOX-0)=False.", False)
    assert parseable == 0
    print("ok  unparseable and conflicting answers")


def test_state_count_mismatch():
    gt = "OPENED(BOX-0)=True.OPENED(BOX-1)=False."
    pred = "OPENED(BOX-0)=True.OPENED(BOX-1)=False.OPENED(BOX-2)=False."
    step_em, state_em, parseable = score_sample(gt, pred, False)
    assert step_em == 0, "extra states must break exact match"
    assert state_em == 1, "recall over gt states is still 1"
    print("ok  extra states: Step-EM 0, State-EM(recall) 1")


def test_self_verification():
    n_checked = 0
    for cfg in TABLE1_CONFIGS + TABLE2_CONFIGS:
        ctx = RunContext(cfg)
        for sample_id in range(3):
            s = ctx.generate_sample(sample_id)
            rec = reconstruct_gt_answer(s["workload"], cfg.reverse_gt_val, meta=s["meta"])
            assert rec == s["gt_answer"], (
                f"{cfg.exp_name} sample {sample_id}:\n{rec}\nvs\n{s['gt_answer']}")
            step_em, state_em, parseable = score_sample(
                s["gt_answer"],
                s["gt_answer"] if not cfg.reverse_gt_val else _flip(s["gt_answer"]),
                cfg.reverse_gt_val)
            assert step_em == 1 and state_em == 1 and parseable == 1, cfg.exp_name
            # determinism: same (config, sample_id) -> same sample
            s2 = RunContext(cfg).generate_sample(sample_id)
            assert s2["workload"] == s["workload"] and s2["gt_answer"] == s["gt_answer"]
            n_checked += 1
    print(f"ok  self-verification on {n_checked} samples over "
          f"{len(TABLE1_CONFIGS) + len(TABLE2_CONFIGS)} configs (Step-EM=1, deterministic)")


def _flip(answer: str) -> str:
    return (answer.replace("=True", "=__T__").replace("=False", "=True")
            .replace("=__T__", "=False"))


if __name__ == "__main__":
    test_example4()
    test_perfect()
    test_counterfactual()
    test_unparseable()
    test_state_count_mismatch()
    test_self_verification()
    print("\nALL PHASE-A TESTS PASSED")
