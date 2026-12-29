# API reference

[Back to README](../README.md) · [Methodology](methodology.md) · [Troubleshooting](troubleshooting.md) · [Glossary](glossary.md)

Import everything on this page from `verhulst`, except `plot_growth_analysis`, which lives in `verhulst.plot`.

## `analyze_growth`

```python
analyze_growth(
    time,
    values,
    *,
    prior_exponential=0.5,
    prior_linear=0.5,
    prior_logistic=0.5,
    prior_power_law=0.5,
    min_points=8,
    min_fit_quality=0.85,
    max_weight_ci_width=0.40,
    criterion="aicc",
    evidence_strength="strong",
    irregular="error",
    allow_smoothing=None,
    smoothing_window=3,
    n_starts=8,
    min_relative_range=0.01,
    horizons=None,
    n_boot=500,
    bootstrap_confidence=0.90,
    bootstrap_seed=None,
) -> GrowthAnalysis
```

Analyzes one growing series. See [Input requirements](#input-requirements) for what `time` and `values` may contain.

| Argument | Default | Meaning |
| --- | --- | --- |
| `prior_exponential`, `prior_linear`, `prior_logistic`, `prior_power_law` | `0.5` each | Relative prior weight for each model. Each must be positive. The four values are normalized, so only their ratios matter. For example, `prior_logistic=1.0` with the others at `0.5` gives logistic twice the prior weight of each other model. |
| `min_points` | `8` | Minimum number of observations. Cannot be lower than 5 with AICc or 4 with BIC. With AICc and exactly 5 observations, the logistic model gets zero weight. |
| `min_fit_quality` | `0.85` | If every model's log-scale R² is below this, the result is `neither_model_fits`. |
| `max_weight_ci_width` | `0.40` | Largest allowed width of the bootstrap interval on the winning weight. Wider intervals give `fragile_verdict`. Accepts 0 to 1, where `1.0` turns the check off in default mode. Capped at `0.30` when `irregular="tolerate"`. |
| `criterion` | `"aicc"` | `"aicc"` or `"bic"`. See [Comparing models](methodology.md#comparing-models). |
| `evidence_strength` | `"strong"` | Minimum winning weight: `"positive"` (0.75), `"strong"` (0.95), or `"decisive"` (0.99). |
| `irregular` | `"error"` | `"error"` rejects any decrease. `"tolerate"` accepts mildly noisy data. See [Noisy and irregular data](methodology.md#noisy-and-irregular-data). |
| `allow_smoothing` | `None` | Deprecated. `True` means `irregular="tolerate"`. |
| `smoothing_window` | `3` | Rolling-median window for `irregular="tolerate"`. Must be a positive odd integer. `1` turns smoothing off. |
| `n_starts` | `8` | Number of starting points tried when fitting the logistic curve. At most 9 distinct starting points are used. |
| `min_relative_range` | `0.01` | Rejects series where `(max - min) / max` is below this fraction. Accepts values from 0 up to, but excluding, 1. `0` turns the check off. |
| `horizons` | `None` | List of times, in the same units as `time`, for which to compute logistic intervals. Used only when logistic intervals are computed. |
| `n_boot` | `500` | Number of bootstrap resamples. Lower values run faster. `0` skips bootstrapping and also turns off the `fragile_verdict` check. |
| `bootstrap_confidence` | `0.90` | Coverage of the bootstrap intervals. Changing it also changes how often `fragile_verdict` fires. |
| `bootstrap_seed` | `None` | Integer seed for reproducible results. |

Invalid inputs or options raise `ValueError`.

### Input requirements

- `time` and `values` are one-dimensional sequences of the same length, such as lists, NumPy arrays, or pandas Series.
- Both contain only finite numbers. Remove missing values (NaN) first.
- `time` is strictly increasing. Convert dates to numbers, for example years or days since the start.
- `values` are strictly positive.
- By default, `values` never decrease. Equal consecutive values are allowed.
- There are at least `min_points` observations.
- The range of `values` is at least `min_relative_range` of their maximum.

Observations may be unevenly spaced. The detectors used by `irregular="tolerate"` work on observation order, so they are most reliable with even spacing.

## `GrowthAnalysis`

The result of `analyze_growth`.

| Attribute | Contents |
| --- | --- |
| `preferred_model` | `"exponential"` (accelerating), `"linear"` (steady), `"logistic"` (leveling off), or `"indeterminate"`. |
| `is_indeterminate` | `True` when no verdict was given. |
| `indeterminate_reason` | One of the [reasons](methodology.md#how-a-verdict-is-chosen), or `None`. |
| `p_exponential`, `p_linear`, `p_logistic`, `p_power_law` | Model weights, which sum to 1. |
| `exponential_fit`, `linear_fit`, `logistic_fit`, `power_law_fit` | A [`ModelFit`](#modelfit) for each model. |
| `diagnostics` | A [`Diagnostics`](#diagnostics) object. |
| `assumptions` | An [`AnalysisAssumptions`](#analysisassumptions) object. |
| `logistic_intervals` | [`BootstrapIntervals`](#bootstrapintervals) or `None`. |
| `weight_intervals` | [`WeightIntervals`](#weightintervals) or `None`. |
| `input_time`, `input_values` | The series that was fitted. With `irregular="tolerate"` this is the adjusted series. |
| `time_origin` | The first fitted time. `ModelFit` parameters are relative to it. |
| `transform_log` | Tuple of strings describing adjustments made before fitting. |
| `irregularity` | An [`IrregularityReport`](#irregularityreport) with `irregular="tolerate"`, otherwise `None`. |

`logistic_intervals` is filled when `n_boot > 0`, the logistic model has the highest weight, and at least one model meets `min_fit_quality`. This includes some indeterminate results.

`weight_intervals` is filled when `n_boot > 0` and either the result passed every earlier check or the conditions for `logistic_intervals` hold.

### `summary()`

Returns a multi-line text summary. `print(result)` shows the same text. The `K` and inflection estimates in the summary are bootstrap medians. The summary does not include warnings, so check `result.diagnostics.assumption_warnings` separately.

### `predict`

```python
result.predict(time, *, ci=0.9, n_boot=200, seed=0)
```

Predicts values from the preferred model. `time` uses the same units as the input.

- With `ci` set, returns a `Prediction(low, point, high)` named tuple, or a list of them for several times. Each call runs a new bootstrap, independent of the `n_boot` and `bootstrap_seed` given to `analyze_growth`.
- With `ci=None`, returns a float, or a NumPy array for several times.
- Raises `ValueError` for an indeterminate result.

The bounds show how uncertain the fitted curve is. They leave out noise around the curve, so individual future observations will fall outside them more often than `ci` suggests.

To predict from a specific model, including after an indeterminate result, evaluate its formula yourself. For the exponential model at time 20:

```python
import numpy as np

params = result.exponential_fit.parameters
t = 20.0 - result.time_origin
prediction = params["a"] * np.exp(params["r"] * t)
```

## `ModelFit`

| Attribute | Contents |
| --- | --- |
| `model_name` | `"exponential"`, `"linear"`, `"logistic"`, or `"power_law"`. |
| `parameters` | Mapping of parameter names to values. Can be empty if fitting failed. |
| `fitted_values` | Fitted value at each observation. |
| `log_likelihood`, `bic`, `aicc` | Fit scores. Lower BIC and AICc are better. |
| `log_r_squared` | R² on the log scale. |
| `converged` | Whether the fit succeeded. Failed fits get zero weight. |
| `warnings` | Messages from the optimizer. |

In these formulas, `t` is the time elapsed since the first fitted observation (`time - result.time_origin`):

| Model | Formula | Parameters |
| --- | --- | --- |
| Exponential | `y = a * exp(r * t)` | `a`: value at the start. `r`: growth rate per time unit. |
| Linear | `y = a + b * t` | `a`: value at the start. `b`: increase per time unit. |
| Logistic | `y = K / (1 + exp(-r * (t - t0)))` | `K`: ceiling. `r`: growth rate. `t0`: inflection time. |
| Power-law | `y = a * (t + 1) ** k` | `a`: value at the start. `k`: exponent. |

To express the fitted inflection in your original units, use `result.logistic_fit.parameters["t0"] + result.time_origin`.

## Intervals

### `Interval`

Has `low`, `median`, and `high`. `median` is the median across bootstrap resamples, which can differ slightly from the estimate fitted to the full series. All three are NaN if no resample succeeded.

### `BootstrapIntervals`

`K`, `r`, and `t0` are `Interval` objects. Here `t0` is already in your original time units. `predicted_intervals` holds one `Interval` per entry in `horizons`. `n_boot`, `n_successful`, and `confidence` describe the run.

### `WeightIntervals`

`p_exponential`, `p_linear`, `p_logistic`, and `p_power_law` are `Interval` objects. Also has `n_boot`, `n_successful`, and `confidence`.

## `Diagnostics`

| Attribute | Contents |
| --- | --- |
| `per_capita_slope`, `per_capita_intercept` | Slope and intercept of relative growth regressed on level. |
| `per_capita_slope_std_err`, `per_capita_slope_t_stat`, `per_capita_slope_p_value` | Uncertainty of that slope. The p-value is one-sided for a negative slope. |
| `residual_curvature_score` | Curvature of `log(values)` over time. |
| `residual_curvature_std_err`, `residual_curvature_t_stat`, `residual_curvature_p_value` | Uncertainty of the curvature. The p-value is one-sided for negative curvature. |
| `forecast_exponential`, `forecast_linear`, `forecast_logistic` | `ForecastDiagnostic(median_log_error, convergence_rate, n_windows)`. |
| `signal_agreement` | `SignalAgreement` with flags `per_capita_slope_negative`, `residual_curvature_negative`, `logistic_has_best_forecast`, and their count `levelling_off_votes`. |
| `residual_normality_pvalue`, `residual_autocorr_pvalue` | Shapiro-Wilk and Ljung-Box p-values, or NaN when residuals are negligible. |
| `fit_warnings` | Optimizer warnings from the logistic fit. |
| `identifiability_warnings` | Reasons the logistic curve may be poorly determined. |
| `assumption_warnings` | Warnings when either residual test has p < 0.05. These do not change the verdict. |

## `AnalysisAssumptions`

Records `criterion`, `evidence_strength`, `irregular`, `candidate_models`, and `observation_model`.

## `IrregularityReport`

| Attribute | Contents |
| --- | --- |
| `route` | `"clean"`, `"mild_noise"`, `"last_regime"`, `"deseasonalize"`, or the reason for refusal. |
| `action` | `"fit"` or `"indeterminate"`. |
| `indeterminate_reason` | The reason for refusal, or `None`. |
| `decline_fraction` | Sum of downward moves divided by the range of the series. |
| `max_relative_dip` | Largest single drop as a fraction of the preceding value. |
| `step_score`, `step_index` | Strength and position of the strongest candidate break. |
| `seasonal_score`, `seasonal_period` | Strength and length, in observations, of the strongest candidate cycle. |
| `start_index` | Index in the original input where the analyzed series starts. |
| `irregular`, `smoothing_window`, `transform_log` | Settings used and adjustments made. |

`step_index` and `seasonal_period` can be filled even when no adjustment was applied. Use `route` to see what happened.

## Single-model fits

```python
fit_exponential(time, values, *, min_points=8, min_relative_range=0.01)
fit_linear(time, values, *, min_points=8, min_relative_range=0.01)
fit_logistic(time, values, *, min_points=8, n_starts=1, min_relative_range=0.01)
fit_power_law(time, values, *, min_points=8, min_relative_range=0.01)
```

Each returns a `ModelFit` whose parameters are relative to `time[0]`. These functions require nondecreasing values and have no `irregular` option. For noisy data, call `analyze_growth(..., irregular="tolerate")` and read the fit from the result.

## Bootstrap functions

Use these to bootstrap data directly, for example to get logistic intervals when another model leads.

```python
bootstrap_logistic_intervals(time, values, *, n_boot=500, horizons=None,
                             confidence=0.90, seed=None, require_nondecreasing=True)
bootstrap_model_weights(time, values, *, prior_exponential=0.5, prior_linear=0.5,
                        prior_logistic=0.5, prior_power_law=0.5, criterion="aicc",
                        n_boot=500, confidence=0.90, seed=None, require_nondecreasing=True)
bootstrap_predictions(time, values, *, model_name, prediction_times,
                      n_boot=200, confidence=0.9, seed=None, require_nondecreasing=True)
```

They return `BootstrapIntervals`, `WeightIntervals`, and a list of `Interval`, respectively. `model_name` must be `"exponential"`, `"linear"`, or `"logistic"`, and `prediction_times` must be a list or array. At least 4 observations are required. These functions do not smooth data. Pass `require_nondecreasing=False` to allow decreases.

## `plot_growth_analysis`

```python
plot_growth_analysis(result, ax=None, *, extrapolate_fraction=0.2,
                     show_alternatives=True, envelope=None)
```

Requires `pip install "verhulst[plot]"` and returns a matplotlib `Axes`.

- `ax`: draw on an existing axes.
- `extrapolate_fraction`: how far past the data to extend the curves, as a fraction of the observed span.
- `show_alternatives`: draw the other models as dashed lines. Indeterminate results always show every model.
- `envelope`: draw a 90% band around the fitted curve. By default it appears when the result has a verdict and bootstrap intervals. `True` forces it on for any result with a verdict. Drawing it runs a new bootstrap.

## Type aliases

`ModelName`, `PreferredModel`, and `IndeterminateReason` are `Literal` types for annotating your own code.
