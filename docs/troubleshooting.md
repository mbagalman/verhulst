# Troubleshooting and limitations

[Back to README](../README.md) · [API reference](api.md) · [Methodology](methodology.md) · [Glossary](glossary.md)

## Errors

| Message starts with | What to do |
| --- | --- |
| `could not convert string to float` | Convert dates to numbers, for example `(dates - dates[0]).days` for a pandas `DatetimeIndex`. |
| `at least 8 observations are required` | Collect more data. You can lower `min_points` to 5 with AICc or 4 with BIC, but results from so few points are unreliable, and with AICc and exactly 5 points the logistic model is excluded. |
| `time and values must contain only finite numbers` | Remove missing or infinite values. |
| `time must be strictly increasing` | Sort the data by time and combine or remove duplicate times. |
| `values must be strictly positive` | Use a quantity that is naturally positive. Adding a constant or clipping changes the shape on the log scale and can change the verdict. |
| `values are decreasing in places` | Pass `irregular="tolerate"` if the dips are noise. Verhulst does not analyze declining series. |
| `no growth signal detected` | The values vary by less than 1% of their maximum. If that small change is meaningful, lower `min_relative_range`. |
| `smoothing window must be a positive odd integer` | Use a value such as 3 or 5. |
| `cannot predict from an indeterminate result` | See [`predict()`](api.md#predict) for how to predict from one specific model. |

## Indeterminate results

| `indeterminate_reason` | What to try |
| --- | --- |
| `ambiguous_evidence` | Look at the four weights to see which models compete. More data helps. If exponential leads, see [why accelerating verdicts are uncommon](methodology.md#why-accelerating-verdicts-are-uncommon). |
| `fragile_verdict` | Collect more data, or treat the leading model as tentative. Raising `max_weight_ci_width` relaxes the check in default mode only. |
| `logistic_unidentifiable` | Wait until more of the curve is visible. `result.diagnostics.identifiability_warnings` gives the reason. |
| `signal_disagreement` | Inspect `result.diagnostics.signal_agreement` and plot the fits. |
| `power_law_shape` | Inspect `result.power_law_fit`. See [Power-law growth](#power-law-growth). |
| `neither_model_fits` | Plot the data and look for a break or a shape outside the four models. |
| `regime_shift` | Choose one consistent period yourself. |
| `seasonal_structure` | Remove seasonality yourself before calling Verhulst. |
| `excessive_irregularity` | Compare `decline_fraction` and `max_relative_dip` on `result.irregularity` with the [limits](methodology.md#limits-on-declines). Aggregating to a coarser period can help. |

Decide on settings such as `evidence_strength` and `criterion` before you see the result. Loosening them afterward to obtain a verdict makes that verdict less trustworthy.

## Data that needs care

### Noisy data

By default a single decrease raises an error. Use `irregular="tolerate"` for mild noise, then check `result.irregularity.route` to see what was done. A larger `smoothing_window`, such as 5, smooths more but also blurs real changes.

### Power-law growth

Growth like `y = t ** k` is usually flagged as `power_law_shape` when `time` advances in steps of about 1. The fitted curve adds a fixed offset of one time unit, so the outcome depends on your units. For example, `y = t ** 3` over `t = 1, 2, ..., 20` is flagged, but the same data with `t` multiplied by 30 is called leveling off.

If power-law growth is plausible, express `time` so that consecutive observations are about one unit apart, and inspect the plot.

### Other S-curves and slowing growth

Verhulst fits only the logistic S-curve. Gompertz, Richards, and similar curves may be called leveling off or come back indeterminate. Growth that slows without a ceiling, such as logarithmic growth, has no matching model.

### Sudden changes

In default mode, a jump or a change of regime can produce `neither_model_fits` or a misleading verdict. Use the data from a single regime. `irregular="tolerate"` can find one break automatically, but only with at least 16 observations and at least 8 on each side of it.

### Seasonality

Remove known seasonality yourself when you can. The automatic detector in `irregular="tolerate"` needs evenly spaced data and at least three cycles, and it can mistake noise for a cycle.

### Accumulated random growth

A running total of random increments, such as `1 + cumsum(abs(noise))`, has no underlying growth curve. Verhulst usually returns an indeterminate result for such series, but it can occasionally give a confident verdict. Check that a growth model makes sense for your data.

### Series already near a plateau

If the data still shows some of the slowdown, the usual result is leveling off. If the values barely change, the input is rejected as having no growth signal.

## Other surprises

- **The analysis is slow.** The default 500 bootstrap resamples take several seconds or more. Lower `n_boot` while exploring.
- **Results vary between runs.** Set `bootstrap_seed`.
- **`t0` looks wrong.** `result.logistic_fit.parameters["t0"]` is measured from the first observation. Add `result.time_origin`.
- **`horizons` produced nothing.** Those intervals exist only when the logistic model leads. For other verdicts, use `result.predict()`.
- **Warnings seem missing.** `summary()` omits them. Read `result.diagnostics.assumption_warnings`.
