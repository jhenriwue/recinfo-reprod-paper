"""Reconstruct the ground-truth final state from a workload's text alone,
mirroring process_file() of upstream compile_experiment_results_via_output.py
(single-action lines, env=None branch). Used for Phase-A self-verification
and later for intermediate state probing (Figure 2)."""
import copy

from . import shim  # noqa: F401
from SitTest.Data.SimpleBoxOpeningEnv.action_templates import extract_arguments_from_multi_actions
from SitTest.Data.SimpleBoxOpeningEnv.instruction_gen_pipeline import (
    extract_num_boxes_and_num_keys,
    extract_logic_functor_for_box_and_keys,
)
from SitTest.utils import extract_states, compose_answer_from_status


def walk_states(workload: str, reverse_gt_val: bool, meta: dict = None):
    """Replay the workload text; return (histories, prefixes, meta).

    histories[i] is the full state dict AFTER step i (histories[0] = Step-0),
    prefixes[i] is the workload prefix up to and including that step's line.
    State values are booleans of the TRUE environment state (counterfactual
    initializations are flipped back, as upstream does).

    `meta` (logic_functor/num_boxes/num_keys as stored by the generator)
    plays the role of upstream's pickled `env`. Without it we fall back to
    regex extraction from the instruction, but note the upstream fallback
    `extract_logic_functor_for_box_and_keys` has a greedy-regex bug that
    returns the box functor for the keys as well.
    """
    lines = workload.split("\n")
    box_name = key_name = None
    num_boxes = num_keys = None
    logic_functor = None
    if meta is not None:
        num_boxes, num_keys = meta["num_boxes"], meta["num_keys"]
        logic_functor = meta["logic_functor"]
    all_states = {}
    all_histories = []
    all_prefixes = []
    init_flag = False
    init_state = None
    for line_i, line in enumerate(lines):
        if "Instruction" in line and meta is None:
            num_boxes, num_keys = extract_num_boxes_and_num_keys(line)
            logic_functor = extract_logic_functor_for_box_and_keys(line)
        if "Step-0" in line:
            init_flag = True
            continue
        if init_flag:
            init_state = copy.copy(lines[line_i + 1])
            init_flag = False
            continue
        if "Step" in line and "Step-0" not in line:
            step, box_is, key_is, _box_name, _key_name = extract_arguments_from_multi_actions(line, None)
            if box_name is None and key_name is None:
                box_name, key_name = _box_name, _key_name
                box_init = extract_states(init_state, logic_functor["box"], box_name)
                key_init = extract_states(init_state, logic_functor["key"], key_name)
                all_states = {**box_init, **key_init}
                if reverse_gt_val:
                    for k in all_states:
                        all_states[k] = not all_states[k]
                all_histories.append(copy.deepcopy(all_states))
                all_prefixes.append("\n".join(lines[:line_i]))
            assert box_name == _box_name and key_name == _key_name
            for box_i, key_i in zip(box_is, key_is):
                all_states[f"{box_name}-{box_i}"] = not all_states[f"{box_name}-{box_i}"]
                all_states[f"{key_name}-{key_i}"] = not all_states[f"{key_name}-{key_i}"]
            all_histories.append(copy.deepcopy(all_states))
            all_prefixes.append("\n".join(lines[: line_i + 1]))
    out_meta = {"box_name": box_name, "key_name": key_name,
                "num_boxes": num_boxes, "num_keys": num_keys,
                "logic_functor": logic_functor}
    return all_histories, all_prefixes, out_meta


def reconstruct_gt_answer(workload: str, reverse_gt_val: bool, meta: dict = None) -> str:
    histories, _, m = walk_states(workload, reverse_gt_val, meta=meta)
    return compose_answer_from_status(
        histories[-1], m["box_name"], m["key_name"],
        m["num_boxes"], m["num_keys"], m["logic_functor"]) + "."
