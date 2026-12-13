# Baseline and Chronos validation comparison

The evaluator for [#12](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/12)
uses the [agreed protocol](problem-definition.md) and the split implementation
merged in [PR #27](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/27).
It reads the DVC training and validation blocks. It never opens final test targets.

The [first recorded comparison](experiments/001-baseline-chronos.md) links the
completed runs, scores, execution conditions and expected baseline reproduction.

## Reproduction

Use a fresh checkout on Windows so the repository's LF rule applies to every
tracked text file. Pulling `.gitattributes` alone does not rewrite
files already checked out as CRLF; existing copies need refreshing after saving
any local edits. LF keeps DVC source checksums and the lockfile hash consistent.

1. Install `uv sync --locked --dev --extra forecast`. The optional `forecast`
   dependencies are needed for Chronos; baseline execution and CI use the base environment.
   Linux resolves PyTorch from its CPU index to avoid installing CUDA packages.
   Windows resolves the CUDA 13.0 build for GPU training; it also runs on CPU.
2. Restore the data with `uv run dvc pull -r origin` using your own DagsHub credentials.
   Check `uv run dvc status`; the evaluator rejects missing or modified DVC inputs.
3. Configure your own MLflow credentials as described in [the setup guide](mlflow.md).
4. Run `uv run --extra forecast python -m src.modeling.evaluate`. Each invocation
   creates new runs and a new ignored directory under `reports/evaluation/`.

DVC authenticates separately from MLflow. If the CLI is not already configured,
the same local `.env` credentials can be passed to DVC in memory:

```sh
uv run python - <<'PY'
import os
from dvc.repo import Repo
from src.config import PROJ_ROOT

remote = {
    "url": "https://dagshub.com/pauadal03/MLOps_Endesa.dvc",
    "auth": "basic",
    "user": os.environ["MLFLOW_TRACKING_USERNAME"],
    "password": os.environ["MLFLOW_TRACKING_PASSWORD"],
}
with Repo(str(PROJ_ROOT), config={"remote": {"origin": remote}}) as repo:
    repo.pull(remote="origin")
PY
```

In PowerShell, pass the same script with a here-string:

```powershell
@'
import os
from dvc.repo import Repo
from src.config import PROJ_ROOT

remote = {
    "url": "https://dagshub.com/pauadal03/MLOps_Endesa.dvc",
    "auth": "basic",
    "user": os.environ["MLFLOW_TRACKING_USERNAME"],
    "password": os.environ["MLFLOW_TRACKING_PASSWORD"],
}
with Repo(str(PROJ_ROOT), config={"remote": {"origin": remote}}) as repo:
    repo.pull(remote="origin")
'@ | uv run python -
```

This uses the constructor's configuration override; changing `repo.config`
after initialization can leave the remote filesystem using its earlier settings.
The command does not save credentials to DVC configuration or shell history.

For a fast reproduction of one real baseline, run:

```sh
uv run python -m src.modeling.evaluate --method seasonal_lag336
```

Use `--tracking-uri sqlite:///mlflow.db` for an explicitly local run. Shared
results must use the configured DagsHub server. The supported methods are `all`,
`seasonal_lag48`, `seasonal_lag336`, and `chronos`.

## Method and recorded evidence

Every method predicts the same 48-step targets at all 365 validation origins for
each of the five states: 1,825 forecasts and 87,600 point predictions per method.
Contexts contain the previous 512 observations and may include earlier observed
validation values. The lag-48 and lag-336 baselines repeat their last known cycle.
Chronos uses the pinned revision in `params.yaml`, 20 sampled trajectories and
their median as the point forecast. No project training or fitted preprocessing occurs.

Each state's MAE is reported in the source scale. Its MASE denominator is the
mean lag-336 absolute difference over training observations only, regardless of
which baseline wins. Mean MASE gives each state equal weight.
`mean.mae` is an unweighted source-scale average; it does not normalize differences
in state demand and is not used to select the baseline.
The worst-origin error share uses the largest `ceil(0.05 * origins)` origin errors:
19 of 365 here.
The primary baseline is selected by validation mean MASE, with lag 48 winning a tie.
This selection does not inspect the test block or select a Chronos configuration.

MLflow records the full protocol, model/data/code versions, seed, sample count,
device, float32 dtype, batch size, CPU thread count and dependency environment.
All runs in a comparison share a group ID and a hash of their state/origin/target
table, serialized with LF line endings on every platform. Output artifacts include
`predictions.parquet`, `metrics.json`, training MASE scales, parameters, DVC
references, and the tracking helper's environment
and version files. Local `comparison.json` links the run IDs and selected baseline.

`model_load_seconds` includes checkpoint retrieval/loading. `inference_seconds`
measures the forecast loop, including batch preparation, result transfer, median
calculation and progress logging. It excludes MLflow upload time; the tracking
helper's `run_body_seconds` includes uploads. These are wall-clock measurements,
not isolated kernel latency; energy is measured separately, as described below.
The initial local budget is one hour, batch size 16 and four CPU threads,
recorded in `params.yaml`.
The deadline is checked between batches and before recording a complete result;
an over-budget execution fails rather than reporting a partial comparison.

## Energy measurement

Issue [#39](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/39) adds
energy measurement with CodeCarbon 3.3.1's offline tracker. Only the forecast step
is measured: the seasonal forecast, or Chronos's prediction loop. Model loading
and MLflow uploads are outside the measured block. Each run records:

| Field | Meaning |
| --- | --- |
| `energy.kwh` | Total of the CPU, GPU and RAM energy below |
| `energy.cpu_kwh`, `energy.gpu_kwh`, `energy.ram_kwh` | Energy per component |
| `energy.emissions_kg` | `energy.kwh` times CodeCarbon's carbon intensity for Spain (`ESP`) |
| `energy.duration_seconds` | Duration CodeCarbon measured |
| `energy.<cpu\|gpu\|ram>_method` | How each value was obtained |
| `energy.cpu_model`, `energy.gpu_model`, `energy.codecarbon_version` | Hardware and version |

The artifacts `energy/emissions.csv` and `energy/codecarbon.log` contain
CodeCarbon's own output. When the GPU is measured from power samples (below),
those artifacts report 0 kWh for the GPU; the MLflow metrics add the sampled GPU
energy to CodeCarbon's values. The method parameters distinguish measured values
from estimates; compare energy only between runs with the same methods and hardware.
[Experiment 002](experiments/002-energy-measurement.md) records the measured
validation comparison.

CodeCarbon obtains GPU energy only from NVML's energy counter and records 0 kWh
when the counter is not supported. The tracking helper therefore checks the
counter first. If it is unsupported but NVML reports power samples, the helper
reads those samples every 0.5 s and integrates them; `energy.gpu_method` is then
`nvml power samples (board power)`, and the GPU energy and emissions are added to
CodeCarbon's totals. If neither is available, `energy.gpu_method` records
`not measured` and `energy.gpu_kwh` is omitted rather than logged as zero.
If samples are overwritten before they are read, the run fails.

Observed on Sindri's machine (HP Victus 15L, AMD Ryzen 7 5700G, HP OEM NVIDIA
GeForce RTX 4060, 31 GB RAM, Windows 11):

| Component | Method recorded | Observation |
| --- | --- | --- |
| CPU | `Windows EMI` | Measured by the processor's energy counters |
| RAM | `RAM power estimation model` | Estimated by CodeCarbon at 10 W; not measured |
| GPU | `nvml power samples (board power)` | NVML reports the energy counter and current power as not supported with drivers 610.47 and 617.42, at idle and under load; `nvidia-smi` shows `power.draw` as N/A. The power samples read about 50 W at idle and about 110 W under a synthetic full load (FurMark), against a 115 W power limit. A 10 s measurement under that load gave 3.03 × 10⁻⁴ kWh, a mean of 109 W |

These values have the following scope:

- GPU energy is the board power of the whole device, while CPU energy is
  attributed to this process in CodeCarbon's `process` mode.
- GPU energy includes the device's idle draw, as CodeCarbon's RAM estimate does.
  With the default `device: cpu`, Chronos inference runs on the CPU, so its GPU energy
  is mainly idle draw.
- Emissions use CodeCarbon's annual energy mix for Spain (0.174 kg CO₂eq/kWh in
  version 3.3.1), not the grid's intensity at the time of the run.

## Fine-tuning

[#13](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/13) fine-tunes the
pinned checkpoint on the training block; [Experiment 004](experiments/004-chronos-fine-tuning.md)
records the options, results and test plan. Training is configured for an NVIDIA GPU
(`device: cuda`); on Windows, `uv sync --locked --dev --extra forecast` installs the
CUDA build of PyTorch. The settings are in `params.yaml` under `fine_tuning`, and each entry of
`fine_tuning_options` changes one of them.

```sh
# Save the untrained checkpoint as the control
uv run python -m src.modeling.train --control
# Train one option with one seed
uv run python -m src.modeling.train --option 1-reference --seed 8
# Score a checkpoint on validation on the GPU
uv run python -m src.modeling.evaluate --method chronos --device cuda --checkpoint models/fine-tuning/<training run ID>/final
# Or train and score several options and seeds in one process
uv run python -m src.modeling.fine_tune_round --option 1-reference --option 2-lower-lr --seed 7 --seed 8
```

The round command continues after a failed run and records each outcome under
`reports/fine-tuning/`. It prints the complete summary and exits with status 1
if a run failed, GPU cleanup failed or the time budget prevented a run from
starting. A cleanup error is recorded separately so the original outcome
remains visible. Use a finite, positive value for `--max-hours`.

Each training run saves its checkpoints under `models/fine-tuning/<training run ID>/`,
which Git ignores: `final` loads with `from_pretrained`, `step-<n>` are intermediate
checkpoints, and LoRA runs also save their adapter in `adapter`. New full checkpoints
include `training_metadata.json`, which binds the MLflow training run ID to the
SHA-256 of `model.safetensors`. Evaluation validates that hash before recording the
training lineage; a checkpoint without metadata records an unknown run ID (`null`).
Directory names are not treated as evidence of a training run. Batches of 32 are
trained as two micro-batches of 16 so that a run fits in 8 GB of GPU memory.

`--block test` scores the test block instead of validation. Use it only for the final
comparison in Experiment 004's plan; select models on validation.

The selected checkpoint is versioned with DVC as `models/chronos-t5-small-fine-tuned`, so
a `dvc pull` without a target now also downloads it (176 MB). To retrieve only the data,
pull `data/raw.dvc` and `dvc.yaml` as targets; the evaluator checks only those.
The versioned sibling `models/chronos-t5-small-fine-tuned.provenance.json` supplies
the run ID and weights hash recorded in Experiment 004 for this existing artifact.
It preserves the published DVC directory and is checked against the retrieved weights
before evaluation. Keep this sidecar with the directory when relocating it; newly
trained checkpoints carry their metadata inside the directory instead.

When the output of these commands is piped or redirected on Windows, set
`$env:PYTHONUTF8 = "1"` first: MLflow prints its run link with an emoji, which the
default code page cannot encode.

## Interpretation and limitations

The [dataset card](DATASET_CARD.md#source-meaning-units-and-clock-limits)
records the physical-unit, time-zone and civil-timestamp limits accepted in
[PR #40](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/40).
Predictions therefore use positional time and the source scale. Holiday and
day-after-holiday error breakdowns from the protocol remain unavailable until a
verified calendar mapping exists; no holiday labels are inferred from positions.
Worst-origin error shares are available independently of that mapping.

The [Chronos paper, dataset table](https://arxiv.org/html/2403.07815v2#A2.T2)
lists Australian Electricity under zero-shot evaluation datasets, separate from
its training datasets. The [pinned model card](https://huggingface.co/amazon/chronos-t5-small/tree/a971ba21945c4f1796b17a91fe69214b5f4ad472)
points to that paper for training disclosure. This is upstream disclosure, not
an independent audit of the checkpoint's pretraining records. We describe it as
untuned in this project and retain that limitation when interpreting results.
Our validation period and metrics also differ from the paper's benchmark.

A fixed seed makes reruns comparable under the recorded software, device, batch
size and origin order. It does not establish bitwise equality across hardware.
Sindri's [Windows lag-336 reproduction and interpretation review](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/28#pullrequestreview-5426279134)
and [verification of the fixes at `89da830`](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/28#pullrequestreview-5455692753)
are recorded in the experiment record. Pablo and Sindri approved that revision;
PR #28 merged on 2026-10-10. Chronos was not independently rerun on Windows.
Fine-tuning is tracked in #13 and final model-card evidence in #7.

The Chronos adapter follows the [upstream usage example](https://huggingface.co/amazon/chronos-t5-small/tree/a971ba21945c4f1796b17a91fe69214b5f4ad472),
with an explicit model revision and shared forecast targets.
