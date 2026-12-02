"""Allocate a fixed inspection budget to the cases with greatest expected savings."""

import argparse
from dataclasses import dataclass
import json
import random


FALSE_PASS_COST = 12.0
FALSE_FLAG_COST = 5.0
REVIEW_COST = 1.75


@dataclass(frozen=True)
class Inspection:
    key: str
    risk: float
    impact: int

    def __post_init__(self):
        if not self.key or not 0 <= self.risk <= 1 or type(self.impact) is not int or self.impact < 1:
            raise ValueError("Inspection needs an ID, a probability in [0, 1], and a positive integer impact")


def automatic_action(case):
    pass_loss = case.risk * case.impact * FALSE_PASS_COST
    flag_loss = (1 - case.risk) * FALSE_FLAG_COST
    if pass_loss <= flag_loss:
        return "pass", pass_loss
    return "flag", flag_loss


def route(cases, budget, strategy="cost"):
    if type(budget) is not int or budget < 0:
        raise ValueError("Review budget must be a nonnegative integer")
    if strategy not in ("cost", "uncertainty"):
        raise ValueError("Unknown review strategy")
    actions = {case.key: automatic_action(case) for case in cases}
    if len(actions) != len(cases):
        raise ValueError("Inspection IDs must be unique")

    if strategy == "cost":
        worthwhile = [case for case in cases if actions[case.key][1] > REVIEW_COST]
        ranked = sorted(worthwhile, key=lambda case: (-actions[case.key][1], case.key))
    else:
        ranked = sorted(cases, key=lambda case: (abs(case.risk - 0.5), case.key))
    reviews = {case.key for case in ranked[:budget]}
    return {key: "review" if key in reviews else action for key, (action, _) in actions.items()}


def evaluate(cases, outcomes, plan):
    expected_loss = 0.0
    observed_loss = 0.0
    false_passes = 0
    false_flags = 0
    reviews = 0
    for case in cases:
        action = plan[case.key]
        defective = outcomes[case.key]
        if action == "review":
            reviews += 1
            expected_loss += REVIEW_COST
            observed_loss += REVIEW_COST
        elif action == "pass":
            cost = case.impact * FALSE_PASS_COST
            expected_loss += case.risk * cost
            if defective:
                false_passes += 1
                observed_loss += cost
        elif action == "flag":
            expected_loss += (1 - case.risk) * FALSE_FLAG_COST
            if not defective:
                false_flags += 1
                observed_loss += FALSE_FLAG_COST
        else:
            raise ValueError(f"Unknown action {action!r}")
    return {
        "reviewed": reviews,
        "expected_loss": round(expected_loss, 2),
        "observed_loss": round(observed_loss, 2),
        "false_passes": false_passes,
        "false_flags": false_flags,
    }


def make_demo(seed=18):
    rng = random.Random(seed)
    cases = [
        Inspection(f"I-{index:03d}", rng.betavariate(1.4, 3.5), rng.choice((1, 2, 4)))
        for index in range(1, 241)
    ]
    outcomes = {case.key: rng.random() < case.risk for case in cases}
    return cases, outcomes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--budget", type=int, default=30, help="Maximum number of reviews")
    parser.add_argument("--seed", type=int, default=18)
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("Review budget must be nonnegative")
    cases, outcomes = make_demo(args.seed)
    plans = {
        "automation_only": route(cases, 0),
        "closest_to_half": route(cases, args.budget, "uncertainty"),
        "cost_aware": route(cases, args.budget),
    }
    print(json.dumps({
        "cases": len(cases), "budget": args.budget, "seed": args.seed,
        "results": {name: evaluate(cases, outcomes, plan) for name, plan in plans.items()},
    }, indent=2))


if __name__ == "__main__":
    main()
