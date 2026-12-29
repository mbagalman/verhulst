# Irregular input design notes (`irregular="tolerate"`)

Internal reference for detector thresholds used by
[`src/verhulst/_irregular.py`](../../src/verhulst/_irregular.py).
User-facing behavior is described in [docs/methodology.md](../methodology.md#noisy-and-irregular-data).

## Defaults

| Knob | Value | Role |
| --- | --- | --- |
| `max_decline_fraction` | 0.35 | Sum of downward moves / observed range |
| `max_single_dip` | 0.25 | Worst single relative dip |
| Step jump score | 6.0 | Log-diff jump + rate-change (MAD units) |
| Step search range | `[min_points, n - min_points]` | Needs `n >= 2 * min_points` |
| Prefer-step vs seasonal | score ≥ 12.0 when both fire | Avoid stacking transforms |
| Seasonal score | 0.28 | Periodogram peak / non-DC power |
| Seasonal dominance | 1.8× runner-up | Suppress broadband noise peaks |
| Seasonal period | 2 to `n // 3` | Measured in observations |
| Fragility cap under tolerate | 0.30 | Effective `max_weight_ci_width` |

## Conflict policy

1. Prefer last-regime / `regime_shift` when the step score fires (and is at least 12.0 if seasonality also fires).
2. Else deseasonalize / `seasonal_structure` when seasonal energy is strong.
3. Else soft-monotone mild-noise fit, or `excessive_irregularity`.

Never apply cumulative-max in this path.

## Known issues

- Candidate breaks always leave `min_points` observations after the break, so `regime_shift` only occurs when that segment fails the decline or growth check.
- Candidate periods are at most `n // 3`, so `seasonal_structure` is reachable only when deseasonalizing produces invalid values.
- On the 300 non-seasonal exponential series in `examples/calibration.py`, 60 were deseasonalized and 18 returned `seasonal_structure`.
