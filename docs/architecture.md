# Serving architecture

One FastAPI process serves the selected Chronos checkpoint on the FIB Virtech
VM. Clients send a complete history with each request. The historical replay
uses the same API and keeps its progress and observations in a separate SQLite
journal. GitHub Actions validates releases and builds the image. An operator
runs deployments on the VM. [Issue #74][architecture-issue]

The three views cover component responsibilities, deployment and one request.
The sources are editable [PlantUML](architecture/). To rebuild the PNGs, run
`java -jar plantuml-1.2025.10.jar -tpng -nometadata docs/architecture/*.puml`
from the repository root.

## Serving decisions

| Topic | Decision and reason | Evidence |
| --- | --- | --- |
| Serving mode | Return one forecast per HTTP request. The request contains all the input the model needs, and replay can call the same endpoint window by window. A scheduled batch job would add a scheduler and an output store for a workload that is driven by requests. | [API](api.md), [replay](replay.md), [Pablo's review note][serving-review] |
| Component boundaries | Keep the API stateless with respect to forecast history. Replay owns the journal, and quality and drift checks consume its records outside the request path. The app records operational metrics. | [EDN-014](edn/0014-serving-architecture.md), [service monitoring](monitoring-service.md) |
| Model lifecycle | Create one predictor at startup. Loading the checkpoint on each request would repeat the startup work. A load failure aborts startup. | [EDN-015](edn/0015-api-model-lifecycle.md) |
| Packaging | Build a CPU image that carries checkpoint provenance. Fetch the selected weights from DVC and mount them read-only at runtime. The baked-in provenance pins which weights the image accepts. | [EDN-016](edn/0016-serving-container.md), [container](container.md) |
| Deployment | Use one service on the course VM. One model process fits the VM and keeps deployment and diagnosis manageable for the team. A release uses two prepared slots on that VM, so a failed candidate can restore the working image, checkpoint and configuration. | [EDN-022](edn/0022-virtech-deployment.md), [deployment and recovery](deployment-release.md) |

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
The model took about 15 s to become ready. Peak container memory was 1.36 GB
under a 2 GiB limit. These runs used one synthetic history with one worker
and two Torch threads. [Serving benchmark](experiments/009-serving-benchmark.md)

## API and model lifecycle

`POST /forecast` takes a state label and 512 finite demand values, oldest
first. The service returns three arrays, `p10`, `p50` and `p90`, each with
48 positions in the source scale, plus the loaded checkpoint's identity.
The state labels the request. `/health` checks the process and `/ready`
checks that the predictor loaded. [API contract](api.md)

At startup the app reads `FORECAST_CHECKPOINT`, `FORECAST_PARAMS_PATH` and
`FORECAST_CPU_THREADS` (default 2). The loader checks the mounted weights
against the provenance file in the image. The container runs offline. A
missing file, hash mismatch or loader error stops startup. [Container
configuration](container.md)

The VM publishes the API on loopback. Reviewers reach it through SSH port
forwarding. A deploy uses a 20-second stop grace period and leaves Docker
automatic restarts off. The operator prepares the release slots and pulls
their images by digest before running `deploy`. The transaction verifies
the candidate and restores the baseline on failure. `recover` resumes a
recovery that remains pending after an interruption or a failed restoration.
[Virtech runbook](virtech-deployment.md) · [Release runbook](deployment-release.md)

## Logical view

![Logical view of serving, monitoring and release](architecture/logical-view.png)

Replay sends forecasts to the API and records the results. Forecast quality
joins them to actuals after the replay releases those observations. The drift
check reads unique released observations and compares them with a training
reference. Prometheus scrapes service metrics and the quality exporter in
the monitoring stack. Grafana reads from Prometheus. See [replay](replay.md),
[forecast quality](forecast-quality.md) and [drift](drift.md).

The release validation job retrieves its inputs from DVC. The publication
workflow pushes the image to private GHCR and keeps the release manifest
and validation evidence in GitHub Actions artifacts. The manifest ties the
image digest to the source, checkpoint, configuration and validation run.
[Publication workflow](image-publication.md)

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

The build on the VM returned 404 for `/metrics`. Prometheus and Grafana are
configured in the Compose stack and have local test evidence. The grey
dashes mark first publication to GHCR, the release rollout and rollback
drill, and monitoring on the VM. Each needs its own check. [Monitoring
scenarios](monitoring-scenarios.md) · [#78][publication-issue] ·
[#102][archive-issue] · [#103][rollout-issue]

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
  The proposed local Compose configuration in [PR #110](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/110)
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
[serving-review]: https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/74#issuecomment-6748899606
[access-evidence]: https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/74#issuecomment-6577891457
[course-guide]: https://github.com/mlops-2627q1-mds-upc/MLOps-2627q1-demos/blob/main/docs/deployment/01_deploy_general.md
[publication-issue]: https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/78
[archive-issue]: https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/102
[rollout-issue]: https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/103
[maturity]: https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning
