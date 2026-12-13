# Serving architecture

Each deployment uses one FastAPI process on the FIB Virtech VM to serve the selected
Chronos checkpoint. Clients send a complete history with each request. Historical
replay uses the same API and keeps its progress and observations in a separate
SQLite journal. GitHub Actions validates releases and builds the image. An
operator runs deployments on the VM. [Issue #74][architecture-issue]

The three views cover component responsibilities, deployment and one request.
The sources are editable [PlantUML](architecture/). To rebuild the PNGs, run
`java -jar plantuml-1.2025.10.jar -tpng -nometadata docs/architecture/*.puml`
from the repository root.

## Serving decisions

| Topic | Decision and reason | Evidence |
| --- | --- | --- |
| Serving mode | Serve the model on demand through a stateless REST API. A client sends the full history and gets one forecast back. The replay client calls the same endpoint for each window. | [EDN-014](edn/0014-serving-architecture.md), [API](api.md), [replay](replay.md) |
| Component boundaries | Replay keeps its progress and delayed observations in SQLite. Quality and drift checks read the journal outside the request path. The API records operational metrics. | [EDN-014](edn/0014-serving-architecture.md), [service monitoring](monitoring-service.md) |
| Model lifecycle | Create one predictor at startup. Loading the checkpoint on each request would repeat the startup work. A load failure aborts startup. | [EDN-015](edn/0015-api-model-lifecycle.md) |
| Packaging | Build a CPU image that carries checkpoint provenance. Fetch the selected weights from DVC and mount them read-only at runtime. The baked-in provenance pins which weights the image accepts. | [EDN-016](edn/0016-serving-container.md), [container](container.md) |
| Deployment | One model process fits the course VM. The single-port stop/start swap uses two prepared release slots. One release serves at a time. If candidate verification fails, the transaction restores the baseline image, checkpoint and configuration. | [EDN-022](edn/0022-virtech-deployment.md), [deployment and recovery](deployment-release.md) |

## Deployment target

We used Virtech because the course account gave us a VM with enough memory
to run the selected model. Template 108 fits the account's 24 GiB system-disk
quota. The Ubuntu 24.04 template we inspected required 30 GiB. Our guest
reports Ubuntu 20.04.6, one vCPU, 3936 MiB RAM and 20,629,221,376 bytes on its
root filesystem. SSH uses the assigned NAT route and requires the UPC network
or VPN. [VM allocation and access][access-evidence]

The alternatives below use the figures in the
[course deployment guide][course-guide]. Access and operating effort for
those providers are estimates.

| Option | Access | Memory | Operating effort | Cost in the guide |
| --- | --- | --- | --- | --- |
| **Virtech (FIB)** | Course VM 2245, SSH checked | 3936 MiB measured | Configure Docker and operate over SSH | Free for one semester |
| AWS free tier | Account setup required | 1 GB | VM, network and budget setup | 12 months free |
| GCP free tier | Account setup required | 0.6 GB | VM, network and budget setup | 12 months and USD 300 credit |
| Azure free tier | Account setup required | 1 to 4 GB by instance | VM, network and budget setup | 12 months free |
| Okteto | Account setup required | 3 GB, with 5 GB storage | Less VM setup, with separate work to provision private weights | Free |
| Team laptop | Available for development | Varies by machine | Local setup and an operator to keep it reachable | Existing hardware |

On 2 November, two isolated runs on Virtech served 94 requests without HTTP
errors. Warm p95 was 4.791 s and 5.028 s at concurrency 1. At concurrency 2 it
rose to 9.189 s and 9.363 s, while throughput stayed around 0.22 requests/s.
The model took about 15 s to become ready. Peak container memory was about
1.266 GiB under a 2 GiB limit. These runs used one synthetic history with one
worker and two Torch threads. [Serving benchmark](experiments/009-serving-benchmark.md)

## API and model lifecycle

`POST /forecast` takes a state label and 512 finite demand values, oldest
first. The service returns three arrays, `p10`, `p50` and `p90`, each with
48 positions in the source scale, plus the loaded checkpoint's identity.
The state labels the request. `/health` checks the process and `/ready`
checks that the predictor loaded. [API contract](api.md)

The logical view shows the API in the 7 December report reference. PR #116
adds `GET /metadata` so a client can read the supported states, input length,
horizon, scale and loaded model before sending a forecast request. It also
adds a complete 512-value example to `/docs`. [PR #116][api-contract-pr]

At startup the app reads `FORECAST_CHECKPOINT`, `FORECAST_PARAMS_PATH` and
`FORECAST_CPU_THREADS` (default 2). The loader checks the mounted weights
against the provenance file in the image. The container runs offline. A
missing file, hash mismatch or loader error stops startup. [Container
configuration](container.md)

The VM publishes the API on loopback. Reviewers reach it through SSH port
forwarding. A deploy uses a 20-second stop grace period and leaves Docker
automatic restarts off. The operator prepares the release slots and pulls
their images by digest before running `deploy`. The transaction stops the
baseline before starting the candidate on the shared port, so the swap interrupts
serving. `recover` resumes a recovery that remains pending after an interruption
or a failed restoration.
[Virtech runbook](virtech-deployment.md) · [Release runbook](deployment-release.md)

## Logical view

![Logical view of serving, monitoring and release](architecture/logical-view.png)

Replay sends forecasts to the API and records the results. Forecast quality
joins them to actuals after the replay releases those observations. The drift
check reads unique released observations and compares them with a training
reference. Prometheus scrapes service metrics and the quality exporter in
the monitoring stack. Grafana reads from Prometheus. See [replay](replay.md),
[forecast quality](forecast-quality.md) and [drift](drift.md).

On 12 December, GitHub Actions retrieved the data and checkpoint from DVC
and validated `43ffa8b`. The [publication workflow](image-publication.md)
pushed two builds of that commit to private GHCR. Each manifest ties its
image digest to the source, checkpoint, configuration and validation run.
Under [PR #123][release-evidence-pr], this repository retains the validation
and publication artifacts in GitHub Actions for 90 days. The three
[archives from 12 December](evidence/virtech-release-2026-12-12.md) expire
on 12 March 2027.

## Deployment view

![Deployment view of the Virtech VM, GitHub and DagsHub with DVC and MLflow](architecture/deployment-view.png)

We started the API on the VM on 2 November with a locally built image.
On 9 December, the same image (source `9624711`, image ID starting
`sha256:780d8e3c4f05`) was still running. Over the assigned SSH route we
checked the VM's loopback endpoint. `/health` and `/ready` returned 200,
and a synthetic TAS request to `/forecast` returned 200 with 48 forecast positions and
ordered p10, p50 and p90 values from the selected checkpoint. The host port `18075` bound only to
loopback and the container had a 2.75 GiB memory limit.
[November deployment record](virtech-deployment.md)

The November build returned 404 for `/metrics`. We kept that service on its
original port during two separate exercises on 12 December.

- **[Monitoring rehearsal](evidence/virtech-2026-12-12.md).** Prometheus
  scraped a local build on an isolated Docker network. Grafana showed the
  outage and recovery. A temporary receiver recorded both the firing and
  resolved alerts from Alertmanager. We removed the test stack afterwards.
- **[Published-image rollout](evidence/virtech-release-2026-12-12.md).**
  We pulled RC1 and RC2 by digest before starting the rollout controller.
  It switched from RC1 to RC2 on a dedicated loopback port. When we stopped
  a fresh RC1 instance before its first forecast, the controller restored
  the same RC2 container. All four HTTP checks passed 30.97 seconds after
  the failed checks. The VM and a separate client verified the forecast.

The dashed paths show the monitoring checks that remain for the published
image, including delivery to the team's webhook.

## Forecast sequence

![Forecast sequence with request, inference and output validation paths](architecture/forecast-sequence.png)

Invalid requests return 422 with field errors. The app returns 503 when
the predictor is absent or inference raises, and 500 if the returned
forecast fails validation. The middleware records HTTP completion,
including errors. The in-flight gauge covers prediction and output
validation. Prometheus scrapes independently every 15 seconds in the
Compose configuration. [API failures](api.md#health-and-failures) ·
[Metric contract](monitoring-service.md#metric-contract)

## Open requirements and automation

- Set the NFR-7 latency target. The two Virtech runs give a baseline for
  that discussion.
- Decide whether the demo needs application-level authentication (NFR-9)
  and set the interval coverage target from validation results (NFR-17).
- Set latency and resource alert thresholds. The
  [service rules](monitoring-service.md#alerts-and-checks)
  cover scrape failures, readiness and missing telemetry.
  See the [open requirements](requirements.md).
- Verify that the team receives both firing and resolved alerts from Virtech.
  The Compose configuration merged in [PR #110](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/110)
  routes service alerts through Alertmanager to an operator-supplied webhook.
  [PR #121](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/121)
  preserves that route when the forecast quality exporter is enabled.
  Quality measurements remain on the dashboard without alert thresholds.

Training and model selection are run by hand and tracked in
[MLflow on DagsHub](mlflow.md).
GitHub Actions runs lint, tests and a container smoke check for PRs.
Operators start real-model validation and publication workflows manually.
They also start the release transaction on the VM. This gives us
automated checks and parts of release packaging. Continuous training
would need an automated training and validation pipeline that delivers
the new model to serving. [Google Cloud maturity levels][maturity]

[architecture-issue]: https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/74
[api-contract-pr]: https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/116
[access-evidence]: https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/74#issuecomment-6577891457
[course-guide]: https://github.com/mlops-2627q1-mds-upc/MLOps-2627q1-demos/blob/main/docs/deployment/01_deploy_general.md
[release-evidence-pr]: https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/123
[maturity]: https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning
