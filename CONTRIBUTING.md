# Contributing to Verhulst

Report bugs and suggest features in [GitHub issues](https://github.com/mbagalman/verhulst/issues). For a surprising result, include the data and the arguments you passed.

## Setup

```bash
git clone https://github.com/mbagalman/verhulst.git
cd verhulst
python -m pip install -e ".[dev]"
```

## Checks

```bash
python -m ruff check .
python -m pytest
```

`tests/test_docs.py` checks documentation links and runs the Quick start. If a change alters the output of any README example, update the README to match.

## Repository layout

| Path | Contents |
| --- | --- |
| `src/verhulst/` | Library source. |
| `tests/` | Test suite. |
| `examples/` | Runnable examples. |
| `README.md`, `docs/*.md` | User documentation. |
| `docs/internal/` | Maintainer notes and project history. |
| `CHANGELOG.md` | User-visible changes. |

## Documentation guidelines

- Keep `README.md` short and focused on getting started. It is also the PyPI page, so use absolute links there.
- Put reference material in `docs/api.md`, behavior and thresholds in `docs/methodology.md`, and advice in `docs/troubleshooting.md`.
- Keep ticket numbers, design history, and comparisons with unreleased behavior out of user documentation, public docstrings, and messages.
- Anything users need in order to understand a result belongs in the user documentation.
- When you change a threshold or check, update `docs/methodology.md` and the relevant docstring in the same change.
- Record user-visible changes under `Unreleased` in `CHANGELOG.md`.

## Releasing

Maintainers release by updating `__version__` in `src/verhulst/__init__.py` and publishing a GitHub Release tagged `v<version>`. Running the Release workflow manually publishes to TestPyPI.
