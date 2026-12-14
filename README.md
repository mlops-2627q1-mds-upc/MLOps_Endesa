# Electricity demand forecasting with Amazon Chronos

**[Quick start](#quick-start)** · [Results](#forecast-accuracy) · [Architecture](#architecture-and-monitoring) · [Deployment](#deployment-and-recovery) · [Report and slides](docs/delivery/README.md) · [Course evidence](#course-evidence)

Our FastAPI service takes **512 half-hourly readings** from one Australian
state and forecasts the **next 48 half-hours**. On a historical test across
five states, the fine-tuned Chronos-T5-small model had **31.9% lower**
[mean absolute scaled error](#forecast-accuracy) than pretrained Chronos.

<picture>
  <source media="(max-width: 640px)" srcset="docs/readme/tasmania-forecast-small.svg">
  <img src="docs/readme/tasmania-forecast.svg" alt="Tasmania’s first validation forecast. The median first peaked at step 14, when demand reached 570. Only 24 of 48 readings fell inside the nominal 80% interval.">
</picture>

On [Tasmania’s first validation day](docs/delivery/slidev/data/tasmania.json),
Chronos got the timing of the peak right. Demand reached **570.0** at step 14,
above the model’s 90th percentile of **565.5**. Only half the readings fell
inside the expected 80% interval. We [replayed 30 days](#interval-coverage)
to see whether this happened in the other states too.

## Quick start

With Git, [uv](https://docs.astral.sh/uv/getting-started/installation/) and
Python 3.11, run the API tests from a clean checkout. They use a test predictor
and need no DagsHub account, dataset or model weights.

```sh
git clone https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa.git
cd MLOps_Endesa
uv sync --locked --dev
uv run --locked pytest -q tests/test_api.py
```

Expect [97 API tests](tests/test_api.py) covering startup, forecasts, malformed
requests and model failures. Run `make lint` and `make coverage` on macOS,
Linux or WSL. For native Windows, use the [PowerShell checks](docs/setup.md#troubleshooting-on-windows).

<details>
<summary><strong>Verify the Tasmania chart with Python</strong> · No model or downloads</summary>

Run this in Python from the repository root. The [plotted values](docs/delivery/slidev/README.md#figures-and-credits)
come from the first validation forecast. An observation on either boundary counts as inside.

```python
import json
from pathlib import Path

example = Path("docs/delivery/slidev/data/tasmania.json")
steps = json.loads(example.read_text())["steps"]
inside = sum(s["low"] <= s["actual"] <= s["high"] for s in steps)
step, peak = max(enumerate(steps, 1), key=lambda pair: pair[1]["actual"])
print(f"{inside} of {len(steps)} inside the interval")
print(f"Step {step} reached {peak['actual']:.1f}, p90 was {peak['high']:.1f}")
```

The output should show 24 of 48 inside the interval and a peak of 570.0 at step 14.

</details>

<details>
<summary><strong>Run the trained model and send a forecast</strong> · Requires DagsHub access</summary>

Configure [DVC authentication](docs/evaluation.md#reproduction) with your own
account. The selected checkpoint is about 176 MiB. The example uses synthetic
data, so you only need the model.

```sh
uv sync --locked --dev --extra forecast
uv run --locked --extra forecast dvc pull -r origin models/chronos-t5-small-fine-tuned.dvc
uv run --locked --extra forecast uvicorn src.api.app:create_app --factory \
  --host 127.0.0.1 --port 8000 --workers 1
```

1. Open `http://127.0.0.1:8000/docs` and execute `GET /metadata` to see the loaded checkpoint.
2. In `POST /forecast`, choose **Try it out** and execute the supplied Tasmania example.
   Expect HTTP 200 and 48 numbers in each of `p10`, `p50` and `p90`.
3. Remove one reading and repeat. A 511-value history should return HTTP 422.
   Stop the server with Ctrl+C.

The [API guide](docs/api.md) includes a complete response and the
[parity test](docs/api.md#selected-checkpoint-comparison-with-the-evaluator-fr-11)
against the offline evaluator.

</details>

<details>
<summary><strong>Validate the data and reproduce the seasonal baselines</strong> · Requires DagsHub access</summary>

With [DVC authentication](docs/evaluation.md#reproduction) configured, retrieve
the raw and processed data separately from the weights.

```sh
uv run --locked dvc pull -r origin data/raw.dvc split
uv run --locked dvc status data/raw.dvc split
uv run --locked dvc repro validate-data
```

Check [`reports/validation.json`](reports/validation.json) for `success: true`,
118 checks and zero failures. The [validation pipeline](docs/data-validation.md)
combines 74 Great Expectations checks with 44 Python checks, including the
positions of Tasmania’s 22 negative readings and every forecast window.

Follow the [baseline commands](docs/replication.md#reproduce-deterministic-validation-baselines-locally)
to log runs to a local MLflow database. Compare on validation. The historical
test block has already been used.

</details>

## Forecast accuracy

The [Monash dataset](docs/DATASET_CARD.md) covers New South Wales, Victoria,
Queensland, South Australia and Tasmania. It records operational demand
excluding a separately reported industrial load. We split the first 230,736
readings per state [in time order](params.yaml). Since the archive’s unit and
local timestamps remain unconfirmed, we kept the original scale and deferred
holiday analysis.

The [DVC pipeline](dvc.yaml) uses the same split and forecast horizon to
build the data blocks and configure the checks that validate them.

<picture>
  <source media="(max-width: 640px)" srcset="docs/readme/data-flow-small.svg">
  <img src="docs/readme/data-flow.png" alt="The split stage reads raw data and params.yaml. The same parameters configure Great Expectations. The validate-data stage checks the raw and processed data and writes validation.json.">
</picture>

After 195,696 training readings per state, we made 365 daily forecasts
for validation and another 365 for testing. We scored all four methods on the same
**87,600 targets per block**. Each forecast used only earlier observations.

| Method | Validation MASE | Test MASE |
| :--- | ---: | ---: |
| **Fine-tuned Chronos** | **0.5649** | **0.5571** |
| Pretrained Chronos | 0.8737 | 0.8175 |
| Previous day (lag 48) | 1.0422 | 0.9885 |
| Previous week (lag 336) | 1.2020 | 0.9617 |

**Lower is better.** We divide each state’s mean absolute error by the mean
absolute error of the weekly baseline on its training data. The table averages
this scaled error (MASE) equally across states. For Chronos, the point
forecast is the median of 20 sampled trajectories.

We used validation to select the [checkpoint](docs/MODEL_CARD.md#checkpoint-and-training-provenance)
and the daily baseline. On the [historical test](docs/experiments/004-chronos-fine-tuning.md#results-on-test),
the selected model beat all three alternatives in every state. Its mean MASE
was **43.6% lower** than the daily baseline.

<details>
<summary><strong>Trace the selected checkpoint and its training cost</strong></summary>

We compared [five training options across three seeds](docs/experiments/004-chronos-fine-tuning.md#results-on-validation).
Full fine-tuning for 1,000 steps with seed 8 gave the lowest validation MASE.
Before opening the test block, we set a [decision margin](docs/experiments/004-chronos-fine-tuning.md#test-plan-and-decision-rule)
of 0.0091 from the spread across seeds. The test differences exceeded that
margin against all three alternatives.

[MLflow](docs/mlflow.md) records the configuration, data versions and run ID.
[DVC](models/chronos-t5-small-fine-tuned.dvc) tracks the selected checkpoint.
The [selected run](docs/MODEL_CARD.md#resources-inference-and-deployment) took
about 678 seconds on an RTX 4060 and used an estimated 0.0276 kWh. The
[experiment total](docs/experiments/004-chronos-fine-tuning.md#cost) was
1.126 kWh over 37 measured runs, including slow attempts.

</details>

## Architecture and monitoring

<picture>
  <source media="(max-width: 640px)" srcset="docs/readme/service-path-small.svg">
  <img src="docs/readme/service-path.svg" alt="The replay client sends a state and 512 readings to FastAPI. It stores the returned quantiles and delayed readings in SQLite. Prometheus collects HTTP metrics separately.">
</picture>

The [API](src/api/) loads the [selected checkpoint](models/chronos-t5-small-fine-tuned.provenance.json)
once at startup. `POST /forecast` returns the 10th, 50th
and 90th percentiles for each step, plus the checkpoint identity. The state
labels the series. Only past demand enters the model.

The [replay client](src/monitoring/) logs its own forecasts in SQLite and
matches them to readings as they become available. Requests from other
clients stay [outside this journal](docs/requirements.md#monitoring).
[Prometheus and Grafana](docs/monitoring-service.md) track readiness, latency,
errors, CPU and memory independently of forecast quality.

The [report’s UML diagrams](docs/delivery/README.md#architecture-diagrams-in-the-report)
adapt Pau Adal’s [designs](docs/architecture.md) for the components,
request sequence and [Virtech deployment](#deployment-and-recovery).

<details>
<summary><strong>Components</strong> · How do forecast scores reach Grafana?</summary>

Once replay matches forecasts with observations, the [quality job](docs/forecast-quality.md)
scores them. Prometheus collects the scores from the exporter and Grafana
queries Prometheus. The drift detector reads demand directly from the journal.

![Serving, monitoring and release components. Prometheus reads service metrics from FastAPI and forecast scores from the quality exporter. Grafana queries Prometheus.](docs/readme/report-architecture.png)

[Open full size](docs/readme/report-architecture.png) · [Diagram source](docs/delivery/report-architecture.tex)

</details>

<details>
<summary><strong>Request sequence</strong> · What happens when a forecast fails?</summary>

Pydantic rejects a 511-reading history with HTTP 422 before Chronos runs.
If prediction fails, the API returns 503. If the model returns invalid
quantiles, the API returns 500. See the [error responses](docs/api.md#health-and-failures).

![A POST request passes through middleware, FastAPI, Pydantic and Chronos. A valid forecast returns 200. Prometheus polls metrics independently.](docs/readme/forecast-sequence.png)

[Open full size](docs/readme/forecast-sequence.png) · [Diagram source](docs/delivery/forecast-sequence.tex)

</details>

<details>
<summary><strong>Grafana</strong> · How quickly did the outage alert fire?</summary>

![Grafana shows the local forecast API going down and recovering. The alert starts about a minute into the outage and clears when the API returns.](docs/delivery/slidev/assets/media/chronos-outage.png)

In the [11 December local Docker test](docs/delivery/slidev/data/chronos-monitoring.json),
Prometheus checked the API every five seconds. The [alert rule](monitoring/service/rules/alerts.yml)
requires one minute of failed checks. The first firing sample came 64.4 seconds
after the stop request. A forecast succeeded 15.1 seconds after restart.
In a [separate Virtech rehearsal](docs/evidence/virtech-2026-12-12.md#outage-and-recovery),
a test receiver got both the outage notification and the resolution.

</details>

### Interval coverage

We replayed the first **30 validation days** with a simulated two-hour delay.
For each state, we compared Chronos and the previous day’s readings against
the same 1,440 observations. The p10–p90 interval should contain about 80%
of observations if the forecasts are calibrated.

<picture>
  <source media="(max-width: 640px)" srcset="docs/readme/validation-replay-small.svg">
  <img src="docs/readme/validation-replay.svg" alt="Thirty-day replay. Chronos has lower MASE than lag 48 in all five states. Interval coverage ranges from 61.25% in Tasmania to 74.93% in New South Wales, below 80% throughout.">
</picture>

Chronos improved on the daily baseline in every state, yet [coverage ranged
from 61.25% to 74.93%](docs/forecast-quality.md#bounded-selected-model-observation).
Demand [exceeded p90](docs/forecast-quality.md#how-often-did-demand-exceed-the-upper-estimate)
**1,060 times out of 7,200 (14.7%)**. We have yet to check calibration at
each forecast step across the full validation period or evaluate the model
for operational grid scheduling.

In a separate [demand drift experiment](docs/drift.md#declared-assessment-and-observed-limitations),
the detector flagged 8 of 30 historical windows without an imposed shift.
We investigate these alerts before deciding whether to retrain.

### Deployment and recovery

GitHub Actions runs [lint and tests](.github/workflows/ci.yml) on pull requests.
An operator starts [validation with the trained model](docs/release-validation.md)
and [publication to GitHub Container Registry](docs/image-publication.md)
separately. The [Docker image](docs/container.md#build-and-provision) carries
the expected SHA-256 hash of the weights. The API refuses to start if the
mounted weights have a different hash.

<picture>
  <source media="(max-width: 640px)" srcset="docs/readme/release-path-small.svg">
  <img src="docs/readme/release-path.svg" alt="On Virtech, a Docker image pulled by digest runs with a read-only Chronos checkpoint from DVC. The controller checks the candidate over HTTP and restores the previous container if verification fails.">
</picture>

<details>
<summary><strong>Deployment diagram</strong> · What ran on the Virtech VM?</summary>

We reached the single FastAPI worker through an SSH tunnel. The
[monitoring rehearsal](docs/evidence/virtech-2026-12-12.md#outage-and-recovery)
used a separate network and a locally built image.

![The workstation, GitHub and DagsHub connect to the Virtech VM. Its rollout controller switches containers. A separate rehearsal network connects a local API, Prometheus, Grafana and Alertmanager.](docs/readme/physical.png)

[Open full size](docs/readme/physical.png) · [Diagram source](docs/delivery/physical.tex)

</details>

On 12 December 2026 we tested two private builds of `43ffa8b` on the FIB
Virtech VM. We kept the checkpoint and settings fixed. Sharing one port
meant each switch interrupted service. The [four checks](src/deployment/verify.py)
covered health, readiness, a valid forecast and rejection of a short history.

| Virtech check | Observed result |
| :--- | :--- |
| [Upgrade](docs/evidence/virtech-release-2026-12-12.md#upgrade-and-controlled-failure) | All four HTTP checks passed **34.6 s** after the stop request. |
| [Rollback](docs/evidence/virtech-release-2026-12-12.md#upgrade-and-controlled-failure) | We stopped the candidate after readiness. The [controller](src/deployment/rollout.py) restored the previous container. Checks passed **31.0 s** after failure detection, **65.2 s** from the stop request. |
| [Consistency](docs/evidence/virtech-release-2026-12-12.md#verification-from-two-machines) | A Mac and the VM repeated one synthetic request before the upgrade, after it and after recovery. All six responses agreed on all 48 medians. |

These timings include verification. The [November VM benchmark](docs/experiments/009-serving-benchmark.md)
measured warm p95 latency of about five seconds with one client and just over
nine with two. We have yet to measure capacity on the December builds.

## Course evidence

The [delivery record](docs/final-delivery.md) links the Virtech runs to their
image digests. The [13 December CI run](docs/delivery/implementation-ci.json)
on `e14004e` recorded **1,180 passed tests, 110 skips and 83% coverage**.

| Milestone | What to inspect |
| :--- | :--- |
| **M1 · Inception** | [Forecasting problem](docs/problem-definition.md) · [Requirements and open items](docs/requirements.md) · [Dataset card](docs/DATASET_CARD.md) · [Model card](docs/MODEL_CARD.md) |
| **M2 · Reproducibility** | [DVC pipeline](dvc.yaml) · [MLflow tracking](docs/mlflow.md) · [Evaluation protocol](docs/evaluation.md) · [Replication](docs/replication.md) |
| **M3 · Quality** | [Data checks](docs/data-validation.md) · [Model behaviour tests](docs/experiments/008-selected-checkpoint-behaviour.md) · [Energy measurements](docs/experiments/002-energy-measurement.md) · [CI](.github/workflows/ci.yml) |
| **M4 · Serving** | [Architecture and UML](docs/architecture.md) · [API contract](docs/api.md) · [VM benchmark](docs/experiments/009-serving-benchmark.md) |
| **M5 · Packaging** | [Container](docs/container.md) · [Release validation](docs/release-validation.md) · [Image publication](docs/image-publication.md) · [Rollback](docs/deployment-release.md) |
| **M6 · Monitoring** | [Service metrics](docs/monitoring-service.md) · [Replay](docs/replay.md) · [Demand drift](docs/drift.md) · [Forecast quality](docs/forecast-quality.md) · [Alert scenarios](docs/monitoring-scenarios.md) |

[Evidence register](docs/rubric-evidence.md) · [Engineering Decision Notebook](docs/edn/README.md) · [Final report sources](docs/delivery/README.md) · [Slidev presentation](docs/delivery/slidev/README.md)

<details>
<summary><strong>Repository structure</strong></summary>

| Path | Contents |
| :--- | :--- |
| [`src/`](src/) | Data preparation, evaluation, training, serving, deployment and monitoring |
| [`data/`](data/) and [`models/`](models/) | DVC references for the dataset and weights |
| [`notebooks/`](notebooks/) and [`reports/`](reports/) | Demand exploration and validation outputs |
| [`monitoring/`](monitoring/) | Dashboards, alert rules and recorded scenarios |
| [`tests/`](tests/) and [workflows](.github/workflows/) | Test suite, CI and release workflows |
| [`docs/`](docs/) | Cards, experiments, decisions, guides and delivery sources |

The [setup guide](docs/setup.md) describes the Cookiecutter Data Science
layout and the locked [Python environment](uv.lock).

</details>

## Team members

**Team Endesa · Machine Learning Systems in Production · FIB–UPC · 2026–27**

[Pau Adal](https://github.com/pauadal03) · [Dídac Cayuela](https://github.com/didicayu) · [Antoni Lopera](https://github.com/toni646) · [Sindri Másson](https://github.com/sindrimasson-upc) · [Pablo Pérez Cano](https://github.com/PabloPerezCano)

We track tasks on the [private project board](https://github.com/orgs/mlops-2627q1-mds-upc/projects/3)
and use [issue branches and peer review](CONTRIBUTING.md) for changes to `main`.
See the [repository settings](docs/project-setup.md) for the review and CI rules.

## Citations

- **Data.** Godahewa et al., [Australian Electricity Demand Dataset](https://doi.org/10.5281/zenodo.4659727),
  [Monash Time Series Forecasting Archive](https://openreview.net/forum?id=wEc1mgAjU-), 2021.
  The demand figures use [rounded extracts](docs/delivery/slidev/README.md#figures-and-credits)
  derived from `tsibbledata` under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Model.** Ansari et al., [Chronos: Learning the Language of Time Series](https://openreview.net/forum?id=gerNCVqqtR),
  TMLR, 2024. The [pinned Chronos-T5-small weights](https://huggingface.co/amazon/chronos-t5-small/tree/a971ba21945c4f1796b17a91fe69214b5f4ad472)
  use Apache 2.0.

<details>
<summary>BibTeX</summary>

```text
@InProceedings{godahewa2021monash,
    author = "Godahewa, Rakshitha and Bergmeir, Christoph and Webb, Geoffrey I.
              and Hyndman, Rob J. and Montero-Manso, Pablo",
    title = "Monash Time Series Forecasting Archive",
    booktitle = "Neural Information Processing Systems Track on Datasets and Benchmarks",
    year = "2021",
    url = "https://openreview.net/forum?id=wEc1mgAjU-"
}
```

```text
@article{ansari2024chronos,
    title={Chronos: Learning the Language of Time Series},
    author={Ansari, Abdul Fatir and Stella, Lorenzo and Turkmen, Caner
            and Zhang, Xiyuan and Mercado, Pedro and Shen, Huibin
            and Shchur, Oleksandr and Rangapuram, Syama Syndar
            and Pineda Arango, Sebastian and Kapoor, Shubham
            and Zschiegner, Jasper and Maddix, Danielle C.
            and Mahoney, Michael W. and Torkkola, Kari and Gordon Wilson, Andrew
            and Bohlke-Schneider, Michael and Wang, Yuyang},
    journal={Transactions on Machine Learning Research},
    issn={2835-8856},
    year={2024},
    url={https://openreview.net/forum?id=gerNCVqqtR}
}
```

</details>
