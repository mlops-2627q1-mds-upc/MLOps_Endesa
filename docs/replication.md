# Replication and release evidence

The [report and slides](delivery/README.md) use the [reviewed implementation at
`e14004e`](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/tree/e14004e927c4f15b2521a77f92000d846c58cef3).
Record `git rev-parse HEAD` before comparing results. The [delivery record](final-delivery.md)
links each result to the run that produced it.

The [17 October verification record](evidence/submission-replication-2026-10-17.json)
identifies the exact executed commits, successful repeated DVC reproduction,
retrieved checkpoint identity and deterministic baseline results.
[Coverage snapshots](evidence/coverage-2026-10-17.md) distinguish the component
baselines from the combined checks.

## Environment and fast checks

Clone the organization repository, check out the reviewed commit, and follow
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
uv run --locked dvc status data/raw.dvc split
```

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

## Local monitoring and release route

The [scenario guide](monitoring-scenarios.md#local-execution) provides bounded
in-process controls that load no checkpoint. Use a fresh output directory for
each run. Fresh Alibi uses the separate locked drift environment; Docker scenarios
use a fixture image built from the pinned source and a unique owned target.
Recorded compact local results are in
[`monitoring/scenarios/local-evidence-2026-11-12.json`](../monitoring/scenarios/local-evidence-2026-11-12.json).

## Published images and recovery

On 12 December we [validated the selected model](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49009274205)
on [`43ffa8b`](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/tree/43ffa8be5495c43eba611893214daa64059deacd) and published two private builds of that commit. The
[Virtech record](evidence/virtech-release-2026-12-12.md) gives both digests,
the stop and restart times, and the checks we ran from the VM and a Mac.
A reviewer can compare the receipts with that record without changing the service.

For a new release, use the following procedure with the team's release operator.

1. Record the full reviewed commit and run [release validation](release-validation.md#manual-github-workflow).
   Save the run ID, attempt and artifact digest with the downloaded archive.
2. Follow the [private publication guide](image-publication.md). Verify the
   package visibility and manifest, then pull the image by digest on Linux amd64.
3. With the selected checkpoint mounted read-only, check health, readiness, a
   forecast and an invalid request. Expect HTTP 200, 200, 200 and 422.
4. On the authorised Virtech VM, follow the [rollout runbook](deployment-release.md).
   Record the baseline and its settings before deployment. After a controlled
   failure, verify the restored identity and repeat the four HTTP checks from
   a separate client. Save the receipts and timestamps with the release.
