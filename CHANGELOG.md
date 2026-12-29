# Changelog

All notable changes to Verhulst are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). While the library is at `0.x`, minor versions may include breaking changes.

## [Unreleased]

### Added

- Docstrings for `analyze_growth` and the `fit_*` functions.
- Separate documentation pages for the API, methodology, troubleshooting, and calibration.

### Changed

- Rewrote the README and glossary, and corrected descriptions that did not match the library's behavior.
- Reworded several messages in `summary()`, `transform_log`, and error output. The `neither_model_fits` summary now lists the R² of all four models.
- `examples/calibration.py` now reports accuracy by confidence range and verdict counts.

## [0.3.0] - 2026-12-28

First release on PyPI.

- `analyze_growth` classifies a growing series as accelerating, steady, leveling off, or indeterminate.
- Model comparison with AICc or BIC, configurable evidence thresholds, and structured reasons for indeterminate results.
- Bootstrap intervals for model weights and logistic parameters, and `predict()` for future values.
- `irregular="tolerate"` for mildly noisy or irregular data.
- Optional plotting with `verhulst.plot.plot_growth_analysis`.
- Requires Python 3.11 or later.
