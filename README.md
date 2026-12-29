# Verhulst

Verhulst is a Python library that answers one question about a growing time series:

> **Is this growth accelerating, steady, or leveling off?**

It compares a few standard growth curves and gives a verdict only when the evidence is strong. Otherwise it says it can't tell, and explains why.

| Verdict | `result.preferred_model` | Meaning |
| --- | --- | --- |
| accelerating | `"exponential"` | Growth is speeding up. |
| steady | `"linear"` | The series adds about the same amount each period. |
| leveling off | `"logistic"` | The series follows an S-curve toward a ceiling. |
| indeterminate | `"indeterminate"` | The evidence isn't strong or consistent enough. |

## Installation

Requires Python 3.11 or later.

```bash
pip install verhulst
pip install "verhulst[plot]"   # adds plotting with matplotlib
```

## Quick start

```python
from verhulst import analyze_growth

time = list(range(16))
values = [5.1, 7.9, 11.7, 16.7, 25.0, 34.0, 43.9, 56.3,
          66.7, 75.9, 82.9, 89.3, 90.9, 94.6, 95.8, 99.0]

result = analyze_growth(time, values, n_boot=200, bootstrap_seed=0)
print(result)
```

```text
Verdict: leveling off (logistic, 1.00 confidence; 90% CI [1.00, 1.00]).
Estimated ceiling K ~= 99.94 [98.96, 101].
Estimated inflection time ~= 6.483 [6.409, 6.557].
Per-capita slope: -0.005522; forecast log-MAE median (logistic): 0.00893.
```

`K` is the estimated ceiling and the inflection time is when growth was fastest. Brackets show 90% intervals. The last line holds two diagnostics, explained in the [glossary](https://github.com/mbagalman/verhulst/blob/main/docs/glossary.md).

`n_boot=200` makes the example faster than the default of 500, and `bootstrap_seed=0` makes it repeatable.

## Reading the result in code

```python
if result.preferred_model == "logistic":
    k = result.logistic_intervals.K
    print(f"Ceiling between {k.low:.1f} and {k.high:.1f}")  # Ceiling between 99.0 and 101.0
elif result.is_indeterminate:
    print(result.indeterminate_reason)

print(result.p_logistic)  # support for the logistic model, from 0 to 1

for warning in result.diagnostics.assumption_warnings:
    print(warning)
```

The printed summary leaves out warnings about the model's assumptions, so check them separately.

## What your data needs

- At least 8 observations.
- Numeric, strictly increasing times. Convert dates to numbers such as years or days elapsed.
- Positive values with no missing entries.
- By default, values that never decrease.

### Noisy data

Real measurements often dip. Pass `irregular="tolerate"` to smooth mild noise and check for sudden shifts and seasonality:

```python
import numpy as np
from verhulst import analyze_growth

rng = np.random.default_rng(0)
t = np.arange(24.0)
noisy = 100 / (1 + np.exp(-0.35 * (t - 10))) * np.exp(rng.normal(0, 0.05, 24))

noisy_result = analyze_growth(t, noisy, irregular="tolerate", n_boot=200, bootstrap_seed=0)
print(noisy_result.irregularity.route)  # mild_noise
print(noisy_result)
```

## Predicting

```python
pred = result.predict(20)
print(f"{pred.point:.1f} ({pred.low:.1f} to {pred.high:.1f})")  # 99.8 (98.8 to 100.7)
```

This continues from the Quick start. The range covers uncertainty in the fitted curve only. It leaves out noise around the curve, so actual observations will land outside it more often than 10% of the time. Use `ci=None` for just the point value. `predict()` raises `ValueError` when the result is indeterminate.

## Plotting

```python
import matplotlib.pyplot as plt
from verhulst.plot import plot_growth_analysis

plot_growth_analysis(result)
plt.show()
```

## Worked example: world population

The same data can support different conclusions depending on the period you analyze. This example uses 14 estimates of world population in billions.

```python
from verhulst import analyze_growth

years = [1750, 1800, 1850, 1900, 1927, 1950, 1960,
         1970, 1980, 1990, 2000, 2010, 2020, 2022]
population = [0.79, 1.00, 1.26, 1.65, 2.00, 2.50, 3.00,
              3.70, 4.45, 5.33, 6.15, 6.96, 7.84, 8.00]

print(analyze_growth(years, population, n_boot=300, bootstrap_seed=0))
print(analyze_growth(years[5:], population[5:], n_boot=300, bootstrap_seed=0))
```

```text
Verdict: indeterminate (reason: ambiguous_evidence).
No candidate model has enough weight to meet the required evidence strength.
Per-capita slope: +0.0008194; posterior weights: exponential 0.88, linear 0.00, logistic 0.12, power-law 0.00.
Verdict: indeterminate (reason: fragile_verdict).
The criterion favors a single model, but the bootstrap CI on its weight is wide enough that the verdict could swap under resampling -- treat the headline confidence as unreliable.
Estimated ceiling K ~= 12.98 [11.78, 14.2].
Estimated inflection time ~= 2004 [1997, 2012].
Per-capita slope: -0.002296; posterior weights: exponential 0.00 [0.00, 0.00], linear 0.00 [0.00, 0.85], logistic 1.00 [0.14, 1.00], power-law 0.00 [0.00, 0.00].
```

- **1750 to 2022.** Exponential growth leads with a weight of 0.88, below the default threshold of 0.95. Its residuals are also autocorrelated, a warning that the single curve misses part of the pattern.
- **1950 to 2022.** An S-curve fits well, but with only 9 points the choice of model changes too easily when the data is resampled.

## Common settings

| Setting | Use it to |
| --- | --- |
| `irregular="tolerate"` | Accept mildly noisy data. |
| `evidence_strength="positive"` | Lower the required confidence from 0.95 to 0.75. Use `"decisive"` for 0.99. |
| `criterion="bic"` | Compare models with BIC in place of AICc. |
| `n_boot`, `bootstrap_seed` | Control the number of resamples and make results repeatable. |

## Limitations

- Confidence measures support among four candidate curves. It is not the probability that a real process will level off.
- On noisy data, exponential growth rarely reaches the default 0.95 threshold, because an early S-curve looks so similar. See [why accelerating verdicts are uncommon](https://github.com/mbagalman/verhulst/blob/main/docs/methodology.md#why-accelerating-verdicts-are-uncommon).
- High confidence values tend to be somewhat overconfident in simulation. See [calibration](https://github.com/mbagalman/verhulst/blob/main/docs/calibration.md).
- Verhulst handles one series at a time and does not cover declining series or S-curves other than logistic.

## Documentation

- [API reference](https://github.com/mbagalman/verhulst/blob/main/docs/api.md)
- [Methodology](https://github.com/mbagalman/verhulst/blob/main/docs/methodology.md)
- [Troubleshooting and limitations](https://github.com/mbagalman/verhulst/blob/main/docs/troubleshooting.md)
- [Calibration](https://github.com/mbagalman/verhulst/blob/main/docs/calibration.md)
- [Glossary](https://github.com/mbagalman/verhulst/blob/main/docs/glossary.md)
- [Changelog](https://github.com/mbagalman/verhulst/blob/main/CHANGELOG.md)

More examples are in the [`examples`](https://github.com/mbagalman/verhulst/tree/main/examples) folder. They are not installed by pip, so clone the repository to run them:

```bash
git clone https://github.com/mbagalman/verhulst.git
cd verhulst
pip install ".[plot]"
python examples/demo_growth_analysis.py
```

## About the name

The library is named after [Pierre-François Verhulst](https://en.wikipedia.org/wiki/Pierre_Fran%C3%A7ois_Verhulst), who introduced the logistic curve in the 1830s and 1840s to describe growth that cannot continue unchecked.

## Contributing and license

See [CONTRIBUTING.md](https://github.com/mbagalman/verhulst/blob/main/CONTRIBUTING.md). Verhulst is released under the [MIT license](https://github.com/mbagalman/verhulst/blob/main/LICENSE).
