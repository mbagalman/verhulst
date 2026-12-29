# Calibration

[Back to README](../README.md) · [API reference](api.md) · [Methodology](methodology.md) · [Glossary](glossary.md)

Confidence is well calibrated when, among results with confidence near 0.90, about 90% are correct. This page checks that on simulated data.

**In short:** in this simulation the highest confidence values were overconfident. Results at or above the default threshold of 0.95 averaged 99.6% confidence and were correct 90% of the time.

## Setup

[`examples/calibration.py`](../examples/calibration.py) generates 300 series each from exponential, linear, and logistic growth, with 12 to 29 observations and proportional noise between 0% and 10%. Each series is analyzed with `irregular="tolerate"`. To save time, the run uses `n_boot=0` and `n_starts=1`, so the `fragile_verdict` check is off.

A trial counts as correct when the model with the highest weight is the one that generated the data.

## Confidence and accuracy

| Confidence | Trials | Average confidence | Accuracy |
| --- | --- | --- | --- |
| Below 0.60 | 69 | 52% | 41% |
| 0.60 to 0.75 | 82 | 68% | 63% |
| 0.75 to 0.90 | 279 | 83% | 84% |
| 0.90 to 0.95 | 53 | 92% | 66% |
| 0.95 and above | 417 | 99.6% | 90% |

![Accuracy against confidence for 900 simulated series](calibration.png)

Points below the gray diagonal are overconfident. The dashed lines split trials by the true model. They show where errors come from, but they are not calibration curves on their own, since you never know the true model in practice.

## Results by true model

| True model | Highest weight correct | Correct verdict | Wrong verdict | Indeterminate |
| --- | --- | --- | --- | --- |
| Exponential | 89% | 0 | 0 | 300 |
| Linear | 53% | 76 | 29 | 195 |
| Logistic | 100% | 300 | 0 | 0 |

- **Exponential** usually had the highest weight but never reached 0.95. The highest was 0.93. This follows from how similar exponential and early logistic growth are, as explained in [Methodology](methodology.md#why-accelerating-verdicts-are-uncommon). The irregular-data detectors also reacted to some of these series even though none had a real cycle or break.
- **Linear** was the hardest to identify. Of the 141 misses, 87 went to logistic, 45 to power-law, and 9 to exponential. All 29 wrong verdicts in the run were linear series called leveling off.
- **Logistic** was always identified. The simulated curves show most of the S shape, which is an easy case.

Overall, 405 trials produced a verdict and 376 of those (93%) were correct.

## Limits of this check

The series are simulated from three of the same models Verhulst fits, in equal numbers, with the kind of noise it assumes. Real data is less tidy. With bootstrapping on, the `fragile_verdict` check would turn some verdicts into indeterminate results.

## Reproducing

From a clone of the repository with the `plot` extra installed:

```bash
python examples/calibration.py --output calibration.png
```

The run takes a few minutes. Without `--output`, it overwrites `docs/calibration.png`.
