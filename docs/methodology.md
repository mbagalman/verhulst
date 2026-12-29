# Methodology

[Back to README](../README.md) · [API reference](api.md) · [Calibration](calibration.md) · [Troubleshooting](troubleshooting.md) · [Glossary](glossary.md)

## Candidate models

Verhulst fits four curves to the series. Here `t` is the time since the first observation.

| Model | Formula | Verdict if chosen |
| --- | --- | --- |
| Exponential | `y = a * exp(r * t)` | accelerating |
| Linear | `y = a + b * t` | steady |
| Logistic | `y = K / (1 + exp(-r * (t - t0)))` | leveling off |
| Power-law | `y = a * (t + 1) ** k` | indeterminate (`power_law_shape`) |

The power-law model is there to catch shapes the other three describe poorly. Depending on `k`, a power law can speed up or slow down without a ceiling, so it has no verdict of its own. Because the `+ 1` offset is fixed at one time unit, the fit depends on the units of `time`. See [Power-law growth](troubleshooting.md#power-law-growth).

All fits assume log-normal noise, meaning errors are proportional to the level of the series. The logistic ceiling `K` is constrained to lie above the largest observed value. The logistic fit is repeated from several starting points (`n_starts`) and the best one is kept.

## Comparing models

Each model is scored with an information criterion, which rewards a close fit and penalizes extra parameters. Exponential, linear, and power-law each count as 3 parameters and logistic as 4, because the noise level counts as one.

Scores become weights that sum to 1:

```text
weight_i ∝ prior_i * exp(-score_i / 2)
```

The confidence shown with a verdict is the winning model's weight. Read it as relative support among these four models under the log-normal assumption. It is an approximation to a Bayesian probability and says nothing about shapes outside this set.

### AICc or BIC

`criterion="aicc"` is the default. AICc adds a correction for small samples. `criterion="bic"` uses the Bayesian Information Criterion.

The extra penalty on logistic is larger under AICc for up to 21 observations and larger under BIC from 22 on. Choose a criterion before looking at the results.

### Why accelerating verdicts are uncommon

A logistic curve with a very high ceiling looks almost exactly like exponential growth. When the two fit equally well, exponential's only advantage is having one fewer parameter. That limits how much weight it can get:

| Observations | AICc | BIC |
| --- | --- | --- |
| 8 | 0.99 | 0.74 |
| 10 | 0.95 | 0.76 |
| 15 | 0.87 | 0.80 |
| 20 | 0.83 | 0.82 |
| 30 | 0.79 | 0.85 |

These are the weights exponential receives when logistic fits equally well, the other models have no weight, and priors are equal. With noisy data and more than 10 observations, an exponential series therefore usually comes back as `ambiguous_evidence` at the default threshold, even though exponential leads. `evidence_strength="positive"` lowers the threshold to 0.75.

## Evidence thresholds

| `evidence_strength` | Minimum weight | Approximate score gap |
| --- | --- | --- |
| `"positive"` | 0.75 | 2 |
| `"strong"` (default) | 0.95 | 6 |
| `"decisive"` | 0.99 | 10 |

The bands are loosely based on Kass and Raftery's (1995) scale for Bayes factors. The score gaps assume two competing models.

## How a verdict is chosen

Checks run in this order, and the first one that fails becomes `indeterminate_reason`.

| Order | Reason | When it happens |
| --- | --- | --- |
| 1 | `regime_shift` | A break was found and the data after it is too irregular or too flat. |
| 1 | `seasonal_structure` | A cycle was found but could not be removed. |
| 1 | `excessive_irregularity` | Downward moves exceed the [limits](#limits-on-declines). |
| 2 | `neither_model_fits` | Every model's log-scale R² is below `min_fit_quality`. |
| 3 | `power_law_shape` | Power-law has the highest weight, by any margin. |
| 4 | `ambiguous_evidence` | The highest weight is below the `evidence_strength` threshold. |
| 5 | `logistic_unidentifiable` | Logistic leads but its curve is [poorly determined](#identifiability). |
| 6 | `signal_disagreement` | Logistic leads but fewer than two of three [supporting signals](#supporting-signals) agree. |
| 7 | `fragile_verdict` | The bootstrap interval on the winning weight is wider than `max_weight_ci_width`. |

The first three apply only with `irregular="tolerate"`.

## Identifiability

A logistic fit is treated as poorly determined if any of these holds. The span is the length of the observed period, with a minimum of 1.

- `K` is more than 100 times the largest observed value.
- The inflection is more than half a span after the end, and the largest value is below 25% of `K`.
- The inflection is more than two spans after the end.
- The inflection is more than two spans before the start.

These rules use the fitted parameters only. A narrow bootstrap interval on `K` does not override them. The specific rule appears in `result.diagnostics.identifiability_warnings`.

## Supporting signals

A logistic verdict needs at least two of these three signals:

1. **Per-capita slope.** Relative growth, `(Δy / Δt) / y`, falls significantly as `y` rises (one-sided p < 0.05).
2. **Log-residual curvature.** A quadratic fitted to `log(y)` over rescaled time bends downward significantly (one-sided p < 0.05).
3. **Forecast error.** Logistic has the lowest median error when each model repeatedly predicts the next observation from the ones before it.

This check applies only to logistic verdicts. The first two signals are also negative for linear growth, so they cannot be used to confirm or reject the other verdicts in the same way.

## Uncertainty

Intervals come from a pair bootstrap. Verhulst draws observations with replacement, refits, and reports percentiles of the results.

- **Parameter and weight intervals** show how sensitive the estimates are to which observations were included.
- **Intervals from `predict()`** show uncertainty in the fitted curve. They exclude observation noise and assume the chosen model is right.
- **`fragile_verdict`** needs these intervals, so `n_boot=0` turns that check off. Set `bootstrap_seed` to make borderline results repeatable.

## Residual checks

The leading model's log-residuals are tested for normality (Shapiro-Wilk) and autocorrelation (Ljung-Box). A p-value below 0.05 adds a message to `result.diagnostics.assumption_warnings` and leaves the verdict unchanged. Autocorrelation in particular can make weights look more certain than they should. The tests are skipped when residuals are negligible.

## Noisy and irregular data

With `irregular="tolerate"`, Verhulst first applies a centered rolling median of `smoothing_window` observations. It then tries the following in order.

1. **Regime break.** With at least twice `min_points` observations (16 by default), Verhulst looks for one abrupt jump or change in growth rate, leaving at least `min_points` observations on each side. If it finds one, it analyzes only the later segment. If that segment breaks the decline limits or is too flat, the result is `regime_shift`.
2. **Seasonality.** Verhulst looks for a repeating cycle between 2 observations and one third of the series length. If it finds a clear one, it removes the cycle. If removal fails, the result is `seasonal_structure`. When both a break and a cycle are found, the break wins only if it is very strong.
3. **Decline limits.** If the prepared series breaks the limits below, the result is `excessive_irregularity`.

### Limits on declines

Both limits are measured after smoothing and any seasonal adjustment:

- The sum of all downward moves may be at most **35%** of the series range (`max - min`).
- No single drop may exceed **25%** of the preceding value.

### Other effects

- `max_weight_ci_width` is capped at 0.30.
- Fits, predictions, plots, `input_time`, and `input_values` all use the adjusted series. After seasonal adjustment, predictions exclude the seasonal cycle.
- The detectors count observations and ignore the gaps between them, so use evenly spaced data.
- The detectors can react to ordinary noise. Check `result.irregularity.route` and `result.transform_log` to confirm the adjustment makes sense.
