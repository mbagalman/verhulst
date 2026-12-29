# Verhulst Plan and Tracker

Maintainer notes. The status and backlog are current. Everything from
"Project Goal" onward records the decisions behind the first version.
Ticket history is in [TICKETS.md](TICKETS.md) and pre-release changes are in
[prerelease_changelog.md](prerelease_changelog.md). Public behavior is
documented in [docs/methodology.md](../methodology.md).

## Current status

- Published on PyPI as `verhulst` (first release 0.3.0). Publishing a GitHub
  Release triggers `.github/workflows/release.yml`.

## Backlog ideas

- Revisit the evidence threshold for exponential verdicts. The complexity
  penalty alone caps the exponential weight below 0.95 for most sample sizes.
- Make the power-law offset independent of the units of `time`.
- Recalibrate the seasonal and step detectors, which fire on plain noise.
- Decide whether `min_points=5` should be allowed with AICc, since logistic
  then gets zero weight.
- CLI for CSV-driven workflows.
- Richer sigmoidal families (Gompertz, Richards).
- Domain priors or hard bounds on carrying capacity `K`.
- Coverage and typecheck jobs in CI; `SECURITY` and `CITATION.cff`.

## Project Goal (original MVP framing)

Build a public Python library that compares growth shapes for a positive,
increasing time series and returns approximate model-evidence probabilities
with supporting diagnostics — preferring `indeterminate` over false certainty.

## Frozen MVP Decisions (historical)

- Library-first release. No CLI in v1.
- Logistic is the only S-curve proxy mapped to a verdict in v1; power-law is
  diagnostic-only (`indeterminate` when it wins).
- Headline probability is a posterior model weight approximation from AICc
  (default; BIC available) under a shared log-scale observation model.
- Prefer `indeterminate` when evidence is weak or logistic parameters are
  poorly identified.
- v1 input contract is intentionally narrow: univariate, finite, positive,
  nondecreasing data with strictly increasing time (optional smoothing).

## Milestone Checklist

- [x] Create Python package scaffold with `src/` layout
- [x] Implement `fit_exponential`, `fit_logistic`, and `analyze_growth`
- [x] Add dataclass result types for fits, diagnostics, and full analysis output
- [x] Add validation for the v1 data contract
- [x] Add supporting diagnostics and indeterminate-state logic
- [x] Add tests for model recovery, classification, ambiguity, and validation
- [x] Add README, example script, license, and CI workflow
- [x] Publish repository to GitHub
- [x] Add package release workflow and first tagged release
- [x] First successful PyPI publish

## Open Questions and Risks

- AICc/BIC-derived posterior weights are useful and lightweight, but they are
  still an approximation to full Bayesian model evidence.
- Logistic identifiability remains weak in very early-stage data even when the
  optimizer converges numerically.
- Real-world series with noise, seasonality, step changes, or short pullbacks
  remain only partially in scope (`irregular="tolerate"` covers mild cases).
- The API intentionally avoids domain-specific priors; that may matter for
  practical forecasting use cases.

## Decision Log (abridged)

- 2026-03-21: Library-first MVP; model evidence under explicit assumptions;
  narrow positive/nondecreasing input contract.
- Later tickets: linear and power-law candidates; AICc default; signal-
  agreement and fragile-verdict gates; smoothing; plot helper; rename from
  Verge to GrowthShape.
- 2026-12-28: Renamed from GrowthShape to Verhulst ahead of the first PyPI
  release (`verge` was taken; GrowthShape never shipped to PyPI).
- See [TICKETS.md](TICKETS.md) for the full per-ticket audit trail.
