# Glossary

[Back to README](../README.md) · [API reference](api.md) · [Methodology](methodology.md) · [Troubleshooting](troubleshooting.md)

Plain-language definitions of terms used by Verhulst.

## AICc

The corrected Akaike Information Criterion. A score that balances how well a model fits against how many parameters it has, with an extra correction for small samples. Lower is better. Verhulst uses it by default.

## Autocorrelation

A tendency for neighboring errors to resemble each other. It often means the model misses part of the pattern, and it can make results look more certain than they are.

## BIC

The Bayesian Information Criterion, an alternative to [AICc](#aicc). Select it with `criterion="bic"`.

## Bootstrap

A way to estimate uncertainty by resampling the data many times and refitting. Verhulst uses a *pair bootstrap*, which draws whole `(time, value)` observations with replacement. A 90% interval runs from the 5th to the 95th percentile of the refitted results.

## Carrying capacity (`K`)

The ceiling that a [logistic curve](#logistic-curve) approaches.

## Confidence

In a verdict, the [model weight](#model-weight) of the winning model. In `bootstrap_confidence` and `ci`, the share of bootstrap results covered by an interval.

## Convergence rate

The share of [forecast checks](#forward-chaining-forecast) in which a model could be fitted.

## Evidence strength

How large the winning model's weight must be before Verhulst gives a verdict: 0.75, 0.95, or 0.99.

## Forward-chaining forecast

A check that fits a model to the first part of a series, predicts the next observation, and repeats with one more observation each time. Verhulst reports the median absolute error on the log scale, labeled `forecast log-MAE median` in the summary. A value of 0.05 is roughly a 5% error.

## Identifiability

Whether the data contains enough information to pin down a model's parameters. Early in an S-curve, many different ceilings can fit almost equally well. Verhulst screens for this with [fixed rules](methodology.md#identifiability).

## Indeterminate

The verdict Verhulst gives when it cannot support one of the other three. `indeterminate_reason` names the [check that failed](methodology.md#how-a-verdict-is-chosen).

## Inflection time (`t0`)

The time when a logistic curve grows fastest, at half its ceiling. `logistic_intervals.t0` uses your original time units. `logistic_fit.parameters["t0"]` counts from the first observation.

## Ljung-Box test

A test for [autocorrelation](#autocorrelation). A p-value below 0.05 suggests it is present.

## Log-normal noise

The assumption that errors scale with the size of the values, so a typical miss is a percentage of the level.

## Log-residual curvature

How much the logarithm of the data bends over time. Exponential growth is a straight line on that scale. Bending downward means relative growth is slowing.

## Logistic curve

An S-shaped curve that starts slowly, speeds up, and then slows toward a ceiling.

## Model weight

Also called a posterior weight. Each model's share of support among the four candidates, between 0 and 1. The weights always sum to 1, even if no candidate describes the data well.

## Per-capita slope

How the relative growth rate changes as the level rises. It is near zero for exponential growth and negative for logistic and linear growth. Its size depends on the units of your data.

## Power law

Growth of the form `y = a * t ** k`. Verhulst fits one to detect shapes its other models miss.

## Prior

The relative weight given to a model before seeing the data.

## R²

The share of variation a model explains, where 1 is a perfect fit. Verhulst computes it on the log scale.

## Regime shift

An abrupt change in the level or growth rate of a series.

## Residual

The difference between an observed value and the fitted curve.

## Rolling median

A smoother that replaces each value with the median of that value and its neighbors.

## Shapiro-Wilk test

A test of whether values follow a normal distribution. A p-value below 0.05 suggests they do not.

## Verdict

The answer shown in the summary: accelerating, steady, leveling off, or indeterminate. In code it is stored as a model name in `preferred_model`.
