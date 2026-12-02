# Human Review Router

Allocate a limited review budget to synthetic quality inspections. A missed defect can cost much more than an unnecessary flag. The router uses each item's predicted risk and potential impact to decide whether to pass, flag or request review.

## Run it

Use Python 3.10 or later and run from this folder.

```sh
python router.py --budget 30 --seed 18
python -m unittest -v
```

## Decision policy

- Passing an item has expected loss `risk × 12 × impact`.
- Flagging an item has expected loss `(1 − risk) × 5`.
- Review costs 1.75 units. The simulation assumes a reviewed item receives the correct disposition.

Choose the cheaper automatic action first. Then rank items by how much review would reduce expected loss. Send the highest-value cases to review until capacity is reached. Outcomes are used only when evaluating a plan.

## Reproducible result

The default synthetic fixture has 240 inspections. The uncertainty baseline reviews cases closest to a probability of 0.5. Both review strategies have 30 slots.

| Strategy | Reviews | Expected loss | Observed loss | Missed defects | False flags |
| --- | ---: | ---: | ---: | ---: | ---: |
| Automatic only | 0 | 657.93 | 598.00 | 8 | 98 |
| Closest to 0.5 | 30 | 634.13 | 565.50 | 8 | 81 |
| Expected-cost routing | 30 | 586.76 | 501.50 | 7 | 73 |

This result relies on simulated risks that are calibrated by construction, equal review effort, and perfect review outcomes. An extension could include reviewer errors, variable review times and scores with calibration drift, then compare across several seeds.

This is an AI-assisted portfolio project. The model scores, labels and costs are synthetic.
