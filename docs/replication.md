# Replication and release evidence

The [delivery checklist](final-delivery.md) identifies the implementation used
by the [draft report and slides](delivery/README.md). The team still needs to
freeze the release commit. Record `git rev-parse HEAD` before each check.

The [17 October verification record](evidence/submission-replication-2026-10-17.json)
identifies the exact executed commits, successful repeated DVC reproduction,
retrieved checkpoint identity and deterministic baseline results.
[Coverage snapshots](evidence/coverage-2026-10-17.md) distinguish the component
baselines from the combined checks.

## Environment and fast checks

Clone the organization repository, check out the chosen commit, and follow
[setup](setup.md#setup-from-a-clean-checkout) for Python 3.11 and uv. Then run:

```sh
uv sync --locked --dev
make lint
make coverage
```

`make coverage` runs the default pytest suite and measures statements and branches
across `src/`. CI publishes its summary. No minimum coverage threshold has been
set. Default CI needs no credentials, data download or model weights; real-data
checks skip when their DVC inputs are absent, and real-model checks are opt-in.
The coverage percentage changes with the measured source and available tests;
do not copy a percentage from a different commit or environment.

## Retrieve and validate data and model artifacts

DVC and MLflow authentication are separate. Use your own authorized DagsHub
account; [the evaluation guide](evaluation.md#reproduction) provides an in-memory
DVC configuration example. Keep credentials out of Git and commands saved in
shell history. Once authentication is available:

```sh
uv run --locked dvc pull -r origin
uv run --locked dvc status
uv run --locked dvc repro
```

The unrestricted pull includes raw data, processed blocks and the selected
checkpoint (approximately 176 MiB), not just raw data. To retrieve only data:

```sh
uv run --locked dvc pull -r origin data/raw.dvc split
```

Use the stage name `split` once. When we listed its four outputs alongside
`data/raw.dvc`, DVC returned success but restored only the raw data. Check
that `data/processed` contains `train.parquet`, `validation.parquet`,
`test.parquet` and `origins.parquet` before running validation.

The successful validation report has `success: true`, zero failures and **118
aggregate checks: 74 GX expectations and 44 Python checks**. The Python checks
are grouped in four categories; they are already included in 118. Reproduction
must preserve the raw and processed hashes in `data/raw.dvc` and `dvc.lock`.
The validation pass checks held-out data integrity; it does not fit a model or
score a new forecast on the consumed test block.

To inspect the selected checkpoint's weights-bound training identity:

```sh
uv run python -c "from pathlib import Path; from src.modeling.checkpoints import describe_checkpoint; print(describe_checkpoint(Path('models/chronos-t5-small-fine-tuned')))"
```

Expected weights SHA-256:
`746f9c3a9b61d452754f461a64c1529b2c07d8327ab8c33f804daa98c94c8cd9`.
Expected training run: `639eba4cc7e74de08ffab64beee715db`.
The versioned sidecar supports the original published artifact without changing
its DVC hash. A metadata/weights mismatch must fail; an unrelated directory name
is never used to infer the training run.

## Reproduce deterministic validation baselines locally

Use a local MLflow store for this check so it does not create shared experiments:

```sh
uv run python -c "from pathlib import Path; Path('temporary/replication').mkdir(parents=True, exist_ok=True)"
uv run python -m src.modeling.evaluate --method seasonal_lag48 --tracking-uri sqlite:///temporary/replication/mlflow.db
uv run python -m src.modeling.evaluate --method seasonal_lag336 --tracking-uri sqlite:///temporary/replication/mlflow.db
```

Each method should produce 87,600 predictions on 1,825 validation origins:

| Method | Validation mean MASE |
| --- | ---: |
| Lag 48 | 1.042173206687521 |
| Lag 336 | 1.201974712215821 |

The output directory and run IDs are new. Compare predictions and metrics,
not generated run names or timestamps. These commands retain the default
validation block. Do not add `--block test` to a routine replication check.

## Optional selected-model behaviour checks

Install the locked forecast extra and run the existing declared behaviour cases:

```sh
uv sync --locked --dev --extra forecast
uv run --extra forecast python -m src.modeling.minimum_functionality --checkpoint models/chronos-t5-small-fine-tuned --max-seconds 300
uv run --extra forecast python -m src.modeling.directional --checkpoint models/chronos-t5-small-fine-tuned --max-seconds 180
uv run --extra forecast python -m src.modeling.invariance --checkpoint models/chronos-t5-small-fine-tuned --max-seconds 300
```

Run these sequentially. Minimum functionality and directional cases use synthetic
histories; invariance also uses training/validation windows. The reports record
the checkpoint digest, settings, declared limits and every outcome. A nonzero exit
can report a failed behaviour hypothesis, not just a setup problem. Preserve
that evidence; do not change limits to obtain passing results. The base-model
results remain separate. [Experiment 008](experiments/008-selected-checkpoint-behaviour.md)
records the selected-checkpoint outcomes and its two-thread configuration copy.
Use its process-group wrapper for the cooperative invariance deadline: 300 seconds
inside the runner and a 330-second external hard limit.

Historical training and held-out model results are in
[Experiment 004](experiments/004-chronos-fine-tuning.md). This replication route
does not retrain a model, rerun the consumed demand-test comparison, deploy an
API, or write to the shared experiment store.

After retrieving the selected checkpoint, use the [FR-11 API parity command][api-parity-command]
on source that includes PR #116. The test compares all 48 HTTP medians with the
evaluator for each synthetic history under the same CPU and sampling settings.
It runs the evaluator one history at a time and resets the seed for each one.

## Local monitoring and release route

The [scenario guide](monitoring-scenarios.md#local-execution) provides bounded
in-process controls that load no checkpoint. Use a fresh output directory for
each run. Fresh Alibi uses the separate locked drift environment; Docker scenarios
use a fixture image built from the pinned source and a unique owned target.
Recorded compact local results are in
[`monitoring/scenarios/local-evidence-2026-11-12.json`](../monitoring/scenarios/local-evidence-2026-11-12.json).
The selected-model, registry and target checks have separate prerequisites.

1. Before dispatching either release workflow, verify the privacy and retention
   checks in the [delivery checklist](final-delivery.md#remaining-delivery-checklist).
   A private GHCR image does not protect Actions artifacts or failure logs
   ([#107](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/107)).
2. Freeze the reviewed `main` commit. With execution authorization, run
   [bounded release validation](release-validation.md#manual-github-workflow)
   on that SHA. Retain the authenticated run ID, attempt, artifact ID, digest
   and complete successful handoff. Repeat validation if the source changes.
3. Follow [private image publication](image-publication.md) at the same SHA.
   Record the private metadata checks, immutable image digest and trusted
   manifest. First publication requires explicit selection. A 404 alone leaves
   package existence and access unknown.
4. Have an independent reader verify the full evidence, pull the digest and
   start the selected model on native Linux amd64. Record the weights, run ID
   and settings, plus HTTP 200 for `/health`, `/ready` and a valid `/forecast`
   and 422 for invalid input. Check that `/metadata` reports the same loaded
   checkpoint and sampling settings as the forecast.
5. With authorized UPC/VPN access and a verified target, follow the
   [transaction runbook](deployment-release.md) for
   [#103](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/103).
   Start and independently verify a published schema-2 baseline before
   `adopt`. Use the same `STATE/transaction.lock` from provisioning through
   rollout. Pin the current configuration for each deployment attempt.
   After the normal deployment, drill a fresh slot. The runner attempts
   recovery automatically. Use `recover` only if `status` shows a pending
   attempt. Keep the restored forecast and target monitoring timestamps.

[api-parity-command]: https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/289b899d9f514d1fb10d0ecaf7b41bc247c47df0/docs/api.md#selected-checkpoint-comparison-with-the-evaluator-fr-11
