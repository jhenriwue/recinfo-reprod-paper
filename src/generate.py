"""Faithful port of the sample-generation loop of upstream SitTest/run.py.

Scope: traditional format, with_init=True, no action/chat probing, no hints,
no incomplete supervision/query (the settings used for Tables 1-2 and Fig. 2).

Deviation from upstream (user-requested): instead of one global seed for the
whole run, each sample is generated under a seed derived deterministically
from (exp_name, sample_id), so any sample is reproducible in isolation and
cache resumption does not shift the random stream. Per-config objects (env,
instruction, functor candidates) are seeded from exp_name alone.
"""
import hashlib
import random
from types import SimpleNamespace

import numpy as np

from . import shim  # noqa: F401  (must precede SitTest imports)
from SitTest.Data.SimpleBoxOpeningEnv.action_templates import get_action_templates
from SitTest.Data.SimpleBoxOpeningEnv.envs import generateSimpleBoxOpenningSample
from SitTest.Data.SimpleBoxOpeningEnv.instruction_gen_pipeline import generate_initial_instruction_pipeline
from SitTest.Data.SimpleBoxOpeningEnv.logic_functor import logic_functor, generate_random_functor
from SitTest.utils import process_box_key_reference, generateRandomWord


def derive_seed(*parts) -> int:
    h = hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()
    return int(h, 16) % (2**32)


def make_config(shots, irreg_func=False, irreg_arg=False, cf_nl=False, cf_logic=False,
                prerun_max_steps=0, num_box=10, all_sample_num=50):
    assert not (cf_nl and cf_logic)
    cfg = SimpleNamespace(
        num_box=num_box, num_key=num_box, all_sample_num=all_sample_num,
        shots_num=shots, with_init=True,
        with_irreg_func=irreg_func, with_irreg_arg=irreg_arg,
        instruction_counterfactual_nl=cf_nl, instruction_counterfactual_logic=cf_logic,
        prerun_max_steps=prerun_max_steps,
        num_logic_functors=5, max_functor_length=10, max_item_length=10,
        instruction_path=None,  # filled below
    )
    import os
    cfg.instruction_path = os.path.join(shim.UPSTREAM_ROOT, "SitTest", "Data", "instructions.json")
    # upstream exp_name (built BEFORE the with_init decrement of shots_num)
    cfg.exp_name = (
        f"{cfg.all_sample_num}sample_{cfg.num_box}boxes"
        f"{'_irreg_func' if irreg_func else '_NL_func'}{'_irreg_arg' if irreg_arg else '_NL_arg'}"
        f"_{shots}shot_init"
        f"{'_cf_nl' if cf_nl else ''}{'_cf_logic' if cf_logic else ''}"
        f"{'_prerun_' + str(prerun_max_steps) if prerun_max_steps > 0 else ''}"
    )
    cfg.min_steps = shots + 1          # computed before decrement, as upstream
    cfg.shots_num = shots - 1          # with_init consumes one shot
    cfg.reverse_gt_val = cf_nl or cf_logic
    return cfg


class RunContext:
    """Per-config state created once, mirroring upstream globals."""

    def __init__(self, cfg):
        cfg_seed = derive_seed(cfg.exp_name)
        random.seed(cfg_seed)
        np.random.seed(cfg_seed)
        self.cfg = cfg
        self.initial_instruction = generate_initial_instruction_pipeline(
            args=cfg, logic_functor=logic_functor)
        self.env, _, _ = generateSimpleBoxOpenningSample(
            num_box=cfg.num_box, num_key=cfg.num_key, logic_functor=logic_functor)
        self.action_templates = get_action_templates(self.env)
        self.functor_candidates = generate_random_functor(cfg)

    def generate_sample(self, sample_id: int):
        import torch
        cfg = self.cfg
        env = self.env
        seed_i = derive_seed(cfg.exp_name, sample_id)
        random.seed(seed_i)
        np.random.seed(seed_i)

        action_template = self.action_templates[0]
        env.init()
        num_steps = random.sample(range(cfg.min_steps, min(cfg.num_box, cfg.num_key)), 1)[0]

        if cfg.with_irreg_func:
            _functor = random.sample(self.functor_candidates, 1)[0]
            env.logic_functor = _functor
            new_instruction = self.initial_instruction.replace(logic_functor["box"], _functor["box"])
            new_instruction = new_instruction.replace(logic_functor["key"], _functor["key"])
        else:
            new_instruction = self.initial_instruction

        if cfg.with_irreg_arg:
            box_reference = generateRandomWord(cfg.max_item_length)
            key_reference = generateRandomWord(cfg.max_item_length)
            rename_argument = lambda x: process_box_key_reference(x, box_reference, key_reference)
        else:
            rename_argument = lambda x: x

        workload = f"Instructions: {rename_argument(new_instruction)}\n"

        # with_init is always True in our scope
        if cfg.prerun_max_steps > 0:
            prerun_steps = random.sample(
                range(1, min(min(env.num_boxes, env.num_keys) - cfg.shots_num - 1,
                             cfg.prerun_max_steps)), 1)[0]
            for _ in range(prerun_steps):
                all_available_boxes = env.get_available_boxes()
                box_i = random.sample(all_available_boxes, 1)[0]
                key_i = torch.argmax(env.box2keys[box_i]).cpu().item()
                env.update(box_id=box_i, key_id=key_i, by_id=True, known_states_update=False)

        question, answer = env.representation(reverse_value=cfg.reverse_gt_val)
        workload += (f"Step-0: Initialization. Do nothing. \n"
                     f"Question: {rename_argument(question)}\n"
                     f"Answer: {rename_argument(answer)}\n")

        for step_i in range(num_steps):
            all_available_boxes = env.get_available_boxes()
            if len(all_available_boxes) == 0:
                break
            box_i = random.sample(all_available_boxes, 1)[0]
            key_i = torch.argmax(env.box2keys[box_i]).cpu().item()
            workload += f"{rename_argument(action_template(box_i, key_i, step_i + 1))}"
            env.update(box_id=box_i, key_id=key_i, by_id=True,
                       known_states_update=step_i != num_steps - 1)
            if step_i < cfg.shots_num:
                question, answer = env.representation(reverse_value=cfg.reverse_gt_val)
                workload += (f"Question: {rename_argument(question)}\n"
                             f"Answer: {rename_argument(answer)}\n")

        # final test query; gt_answer is NOT reversed (eval flips the parsed gt)
        question, gt_answer = env.representation()
        workload += f"Question: {rename_argument(question)}\nAnswer: "
        gt_answer = rename_argument(gt_answer)

        return {
            "config": cfg.exp_name,
            "sample_id": sample_id,
            "seed": seed_i,
            "num_steps": num_steps,
            "workload": workload,
            "gt_answer": gt_answer,
            # metadata playing the role of upstream's pickled `env` (the
            # regex fallback in instruction_gen_pipeline is buggy: greedy
            # match returns the box functor for the keys too)
            "meta": {
                "logic_functor": dict(env.logic_functor),
                "box_name": rename_argument("BOX"),
                "key_name": rename_argument("KEY"),
                "num_boxes": cfg.num_box,
                "num_keys": cfg.num_key,
            },
        }


TABLE1_CONFIGS = [
    make_config(shots, irreg_func=irr, irreg_arg=irr, cf_nl=cf_nl, cf_logic=cf_logic)
    for cf_nl, cf_logic in [(False, False), (True, False), (False, True)]
    for irr in [False, True]
    for shots in [2, 3, 5]
]

TABLE2_CONFIGS = [
    make_config(shots, irreg_func=irr, irreg_arg=irr, prerun_max_steps=3)
    for irr in [False, True]
    for shots in [2, 5]
]
