# Project structure and development setup

This repository follows the [Cookiecutter Data Science v2](https://cookiecutter-data-science.drivendata.org/)
(CCDS) layout, generated with the options used in the
[course setup guide](https://github.com/mlops-2627q1-mds-upc/MLOps-2627q1-demos/blob/main/docs/project-setup.md):
`uv` as environment manager, `pyproject.toml` as dependency file, Python 3.11,
`pytest` and `ruff`. Tracked in [issue #10](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/10).

## Setup from a clean checkout

Requirements: Git, [uv](https://docs.astral.sh/uv/getting-started/installation/)
(`pip install uv` also works), and **Python 3.11** installed from
[python.org](https://www.python.org/downloads/) (on Windows, `pymanager install 3.11`
also works). uv can download Python 3.11 itself. If Windows blocks the interpreter
or compiled dependencies, see [Troubleshooting on Windows](#troubleshooting-on-windows).

```sh
git clone https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa.git
cd MLOps_Endesa
uv sync --locked --dev
```

On native Windows, use the [two PowerShell checks](#troubleshooting-on-windows)
after syncing. On Linux, macOS or WSL, run the full suite in that environment.

```sh
uv run --locked pytest -rs
```

Other useful commands:

| Command | Purpose |
| --- | --- |
| `uv add <package>` | Add a project dependency (updates `pyproject.toml` and `uv.lock`) |
| `uv add --group dev <package>` | Add a development-only dependency |
| `uv run ruff check` / `uv run ruff format` | Lint and format the code |
| `uv run pylint src tests` | Static analysis and quality score (see below) |
| `make coverage` / `uv run pytest --cov --cov-report=term-missing` | Test statement and branch coverage for `src/` |
| `uv run python -m src.dataset` | Run a module inside the environment |

Commit `pyproject.toml` and `uv.lock` together whenever dependencies change.
`make` targets (`make test`, `make lint`, `make coverage`) are available on systems
with GNU Make.

## Static analysis with Ruff and Pylint

`make lint` runs Ruff first and then Pylint. Both tools are complementary:
Ruff is a fast linter and formatter (style, import order, common errors),
while Pylint does deeper static analysis (docstrings, unused arguments, design
smells such as too many locals or arguments, duplicated code) and gives a global
score out of 10. Tracked in [issue #34](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/34).

`make lint` also runs a focused Ruff check on the demand EDA notebook:

```sh
uv run ruff check --isolated --select E4,E7,E9,F notebooks/1.0-pp-demand-eda.ipynb
```

`--isolated` keeps this check independent of the Python-only Ruff configuration.
The selected rules check syntax/import errors, undefined names and ambiguous
identifiers. The command checks source without formatting or executing cells;
it needs no datasets or model weights. The existing CI lint job runs it through
`make lint`.

The configuration lives in `pyproject.toml` under `[tool.pylint.*]`:

| Setting | Reason |
| --- | --- |
| `max-line-length = 99` | Same limit as Ruff |
| `line-too-long`, `wrong-import-order` disabled | Already enforced by Ruff, avoids duplicated warnings |
| `redefined-outer-name` disabled | pytest injects fixtures by parameter name |
| `no-docstring-rgx = "^(_\|test_)"` | Test names already describe the behaviour; private helpers are exempt |
| `fail-under = 9.0` | Quality gate: the lint job fails if the score drops below 9.0 |
| `fail-on = ["E"]` | Any error message (for example an undefined name) fails the job, even when the score stays above 9.0 |

Score history: 8.89/10 with the default configuration, 9.43/10 after the
configuration above and three small fixes (explicit UTF-8 encoding when reading
files, which matters on Windows, and an explicit exception for the optional
Chronos/torch imports). The remaining messages (missing docstrings in `src`,
unused arguments in template stubs, long evaluation functions) are kept visible
on purpose as technical debt to reduce in later milestones.

The score is a global average, so it depends on the size of the codebase: the
`fail-under` threshold catches large regressions, not a single new warning.
That is why errors are gated separately with `fail-on`.

## Pull request checks

The [CI workflow](../.github/workflows/ci.yml) runs on pull requests to `main`
and pushes to `main`. It uses Ubuntu 24.04 and Python 3.11, installs from the
committed lockfile, then runs `make lint` and `make coverage` in separate jobs. Run
the same checks locally:

```sh
uv sync --locked --dev
make lint
make coverage
```

Coverage measures all modules under `src/`, including branches and modules that
the default suite does not import. The test job prints the per-module report and
publishes it in the GitHub Actions job summary. The baseline is diagnostic:
there is no minimum coverage threshold yet. Data-dependent tests skip when DVC
data has not been retrieved, so the CI report describes the default suite rather
than the separate real-data validation run. Tracked in
[issue #32](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/32).

If a job fails, open its GitHub Actions log and run the failing command locally.
The pytest suite checks package imports, checked-in directories, raw-data DVC
metadata, archive ingestion with offline ZIP/TSF fixtures, and the split and
forecast-origin rules on synthetic series.
CI does not download datasets or model weights or run training. Requiring these
checks before merge is tracked separately in [issue #20](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/20).

### Troubleshooting on Windows

With Python 3.11 and the locked development dependencies installed, run the
following in PowerShell from the repository root. The first command checks
collection. The second runs portable fixtures and shows the reasons for skips.

```powershell
uv run --locked pytest --collect-only -q -rs
uv run --locked pytest -q -rs tests/test_serving_benchmark.py tests/test_ghcr_privacy.py tests/test_portability.py tests/test_release_validation.py
```

The [Windows workflow](../.github/workflows/windows-portability.yml) runs
these checks on every pull request to `main`. A new import anywhere in the
suite can break collection. The full suite runs on Ubuntu.

The four deployment and rollout test modules import helpers that require
`fcntl`. Native Windows skips those modules, benchmark cases using POSIX locks
or process groups, release tests that need POSIX process-group timeouts and
the publication script fixture requiring `/bin/bash`. Two release fixtures
also need permission to create symlinks. The portable tests check artifact
identities, registry responses and how the runner reports missing POSIX support.
Use a Linux checkout inside WSL with its own `uv sync --locked --dev` environment
to exercise the POSIX fixtures. Deployment still requires the
[documented Linux target](virtech-deployment.md).

If Smart App Control blocks the interpreter (`os error 4551`) or a compiled
dependency (`DLL load failed` with an application control policy message), use
WSL. If PowerShell cannot find a pip-installed `uv`, use `py -m uv` in place
of `uv` or install it with the
[official installer](https://docs.astral.sh/uv/getting-started/installation/).

## Source archive verification

[EDN-007](edn/0007-source-archive-integrity.md) records the decision, review and
implementation evidence for this safeguard.

The [downloader](../src/dataset.py) verifies the ZIP's SHA-256 before opening it,
then requires T1-T5 exactly once before writing any Parquet files. A checksum
mismatch or missing, duplicate, or unknown ID raises an error before the output
directory is created or existing outputs are changed. Values remain `float32`,
with the existing state mapping and positional `timestep` index.

The expected ZIP SHA-256 is
`b1439c28a631766bd05ee327f1f430a887b9f53b38a8cd5c0769ded1fd4aaf5a`,
matching the [dataset card](DATASET_CARD.md#dataset-structure-and-provenance).
To download, verify, and inspect the source using an ignored scratch directory:

```sh
uv run python -m src.dataset --output-dir temporary/archive-check/raw
```

This downloads the Zenodo archive into memory and writes the rebuilt files
to the scratch directory. Use an empty directory for a clean rebuild.

To verify the pinned directory hash, run `make data` in a fresh checkout.
DVC checks `data/raw`, which must contain five Parquet files and the empty
`.gitkeep`. It does not check the scratch directory above.

```sh
uv run --locked dvc status data/raw.dvc
uv run --locked dvc fetch -r origin data/raw.dvc
uv run --locked dvc status data/raw.dvc
```

If the first status says `not in cache`, the hash is still unverified.
The fetch requires remote access and fills the cache without replacing the
rebuilt files. Read the second status even if the commands exit with code 0.
Only `Data and pipelines are up to date.` confirms a match. Investigate any
other result before continuing. Keep the pinned metadata unchanged.

The offline ingestion tests use synthetic ZIP/TSF fixtures, require no network or
credentials, and check both new and existing output directories:

```sh
uv run pytest tests/test_dataset.py -q
```

The decision is recorded in [EDN-007 / PR #47](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/47);
implementation and peer review are tracked in [#46](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/46).

## Directory layout

```text
data/
  raw/            Original, immutable source data (DVC, issue #11)
  processed/      Train/validation/test blocks and forecast origins (DVC stage `split`)
models/           Model checkpoints and predictions (DVC / MLflow)
notebooks/        Exploration notebooks, named like 1.0-tl-initial-eda.ipynb
reports/figures/  Generated figures for the reports
src/              Python package with the project code
  config.py       Project paths and configuration
  dataset.py      Data download and preparation
  modeling/       Model training, evaluation and forecasting
tests/            Pytest suite
docs/             Project documentation, cards and EDN
pyproject.toml    Package metadata, dependencies and tool configuration
uv.lock           Exact, locked dependency versions
Makefile          Shortcuts for common tasks
```

The EDA notebook creates `data/external/aus_elec/` on demand to cache pinned
upstream AEMO files for source checks. The cache is ignored by Git and does not
need a checked-in placeholder.

The [forecast interface](inference.md) in `src/modeling/predict.py` provides
`ChronosForecaster` for the [API](api.md) and a command-line tool that reads a
JSON array of 512 history values. For validation over multiple forecast origins,
use `python -m src.modeling.evaluate` as described in the [evaluation guide](evaluation.md).

## Adaptations from the CCDS template

| Change | Reason |
| --- | --- |
| Template generated in a separate folder and copied in, instead of initialising the repository with `ccds` | The repository already existed with the README and M1 documentation, which had to be preserved |
| Package named `src` | Same name as the course demo repository, so its examples apply directly |
| `pytest` and `ruff` moved to a `dev` dependency group | Keeps runtime dependencies separate from development tools, as in the course setup guide |
| Template `README.md`, `docs/` (mkdocs) and `LICENSE` not used | The project README and `docs/` already exist; the licence is a team decision |
| `.env` not committed | It is meant for local secrets; it is listed in `.gitignore` |
| `.gitignore` excludes generated data and model files; `data/raw.dvc` tracks raw data | Checked-in placeholders retain the other layout directories. `data/raw/` is created when DVC data is pulled and is absent from a clean checkout. |
| `.gitattributes` normalises line endings | The team works on Windows and Unix systems; avoids whole-file diffs caused by CRLF/LF |
| Placeholder failing test replaced by smoke tests | Gives a working check from a clean checkout; real data and model tests come in M3 |
| Removed `src/features.py` | Its example loop produced no features; the current forecasting protocol uses the demand sequence directly |
| Removed `src/plots.py` | Its example loop produced no plot; project figures are generated in the EDA notebook |
| Removed `data/interim/` placeholder and `INTERIM_DATA_DIR` | Splits are written directly from raw data to `data/processed/`; there is no interim artifact |
| Removed `data/external/` placeholder and `EXTERNAL_DATA_DIR` | The notebook creates its ignored upstream cache only when needed; production modules do not use the constant |
| Removed `references/` placeholder | Source references and data descriptions are maintained in the project documentation and notebook |
