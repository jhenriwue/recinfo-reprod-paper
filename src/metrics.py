"""Metric computation reusing upstream SitTest.utils verbatim.

Step-EM  = per-sample exact match of the parsed state dict (upstream
           process_gt_answer_response without --f1, binary).
State-EM = recall of matched states (upstream --f1 mode, 'recall' field),
           as used by compile_experiment_results_via_output.py.
Non-parseable responses count as 0 in both metrics and are additionally
reported as a separate rate.
"""
from . import shim  # noqa: F401
from SitTest.utils import process_gt_answer_response


class _NullLogger:
    def warning(self, *a, **k):
        pass

    def info(self, *a, **k):
        pass


NULL_LOGGER = _NullLogger()


def pseudo_response(text: str, model: str = "local-chat"):
    """Shape a raw completion string like an old OpenAI chat response dict."""
    return {
        "model": model,
        "object": "chat.completion",
        "choices": [{"message": {"role": "assistant", "content": text}}],
    }


def score_sample(gt_answer: str, answer_text: str, reverse_gt_val: bool, logger=NULL_LOGGER,
                 collapse_newlines: bool = False):
    """Return (step_em, state_em, parseable) for one sample.

    collapse_newlines=False follows upstream verbatim: the parser keeps only
    the first line of the answer (Appendix D behavior). True is a lenient
    variant that joins a multi-line enumeration before parsing, scoring
    state tracking rather than line formatting.
    """
    if collapse_newlines:
        # keep only answer-enumeration lines: drop echoes of the question
        # ("...=?...") so they cannot be confused with the enumeration;
        # conflicting duplicate states still make the response unparseable
        # (upstream assertion), and extra/missing states still zero Step-EM
        # (exact dict equality).
        kept = [ln for ln in answer_text.splitlines() if "=?" not in ln]
        answer_text = " ".join(" ".join(kept).split())
    resp = pseudo_response(answer_text)
    # binary full-state match (Step-EM)
    _, step_em, _, parseable = process_gt_answer_response(
        gt_answer, resp, logger, f1=False, reverse_gt_val=reverse_gt_val)
    # recall (State-EM)
    _, f1_acc, _, _ = process_gt_answer_response(
        gt_answer, resp, logger, f1=True, reverse_gt_val=reverse_gt_val)
    state_em = f1_acc["recall"] if isinstance(f1_acc, dict) else f1_acc
    return step_em, state_em, parseable


def aggregate(records, reverse_gt_val: bool):
    """records: iterable of dicts with gt_answer and response_text."""
    n = 0
    step_sum = 0.0
    state_sum = 0.0
    parse_sum = 0
    for rec in records:
        step_em, state_em, parseable = score_sample(
            rec["gt_answer"], rec["response_text"], reverse_gt_val)
        n += 1
        step_sum += step_em
        state_sum += state_em
        parse_sum += parseable
    if n == 0:
        return {"n": 0, "step_em": float("nan"), "state_em": float("nan"), "parseable": float("nan")}
    return {
        "n": n,
        "step_em": step_sum / n,
        "state_em": state_sum / n,
        "parseable": parse_sum / n,
    }
