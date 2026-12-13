# Course evidence

The table records the first delivery (M1–M3). The [final delivery record](final-delivery.md)
links M4–M6 to the implementation, tests and remaining checks.
The points below are course rubric weights, not awarded marks.

| Milestone / practice | Points | Evidence and verification | Remaining work |
| --- | ---: | --- | --- |
| M1: Problem and requirements | 6 | [Problem and protocol](problem-definition.md), [requirements](requirements.md), [dataset card](DATASET_CARD.md) and [model card](MODEL_CARD.md). Initial cards were reviewed in PR #8; source limits accepted in PR #40; requirements approved and merged in PR #30. The trained-model card was included in [PR #69](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/69), approved by Toni and merged on 17 October 2026. | Physical-unit and civil-clock limits remain documented; interval coverage and deployment thresholds have proposed values that await team agreement. |
| M1: Coordination | 4 | [Working agreement](../CONTRIBUTING.md), [Project](https://github.com/orgs/mlops-2627q1-mds-upc/projects/3), [EDN](edn/README.md), issue-linked branches and peer reviews. PR #4 is merged. [Repository controls](project-setup.md) require both CI jobs and a peer approval, including for administrators. | [#2](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/2) still needs linked confirmation of Project access for all contributors and lecturers. Delivery contribution consensus/CATME is a human team assessment. |
| M2: Project structure | 5 | [Setup](setup.md) explains the CCDS adaptations, locked uv environment and Windows limitation. Sindri's clean-checkout check and correction were reviewed in PR #14. Toni reviewed the template cleanup and approved PR #69, merged on 17 October 2026; the notebook's optional external cache is preserved. | The Windows application-control limitation remains documented in the setup guide. |
| M2: Code and data versioning | 15 | GitHub Flow with merge commits; raw DVC data from PR #16; chronological blocks and origins from PR #27. [Data versions](DATASET_CARD.md#current-dvc-version-and-storage); [selected checkpoint reference](../models/chronos-t5-small-fine-tuned.dvc) and [weight-bound lineage](../models/chronos-t5-small-fine-tuned.provenance.json). [Replication guide](replication.md) identifies artifact checks and expected deterministic baseline results. | Pin the final reviewed submission commit in the report and verify that reviewers can retrieve private artifacts under their own accounts. |
| M2: Experiment tracking | 5 | [MLflow helper](mlflow.md) and EDN-002 merged in PR #26. [Experiment 001](experiments/001-baseline-chronos.md) records comparable validation runs and Windows reproduction; PR #28 is merged. [Experiment 004](experiments/004-chronos-fine-tuning.md) links training, validation and predeclared test runs. Fine-tuning and the metadata repair were included in approved and merged PR #69. | Reviewer access to shared runs remains a delivery check; historical evaluations retain their original execution records. |
| M3: Energy awareness | 5 | [Experiment 002](experiments/002-energy-measurement.md) and [EDN-005](edn/0005-energy-measurement.md); CodeCarbon changes merged in PR #41. Experiment 004 separates training from evaluation, records retained failed/slow attempts and the avoidable GPU-memory cost. Its 1.126 kWh total covers measured runs; one timeout has no energy record. | Review the training/accuracy trade-off. Serving energy remains unmeasured. |
| M3: Quality assurance | 10 | CI runs Ruff, notebook lint, Pylint (at least 9.0 and no errors), pytest and statement/branch coverage; no coverage threshold has been set. [Data validation](data-validation.md) reports 118 aggregate checks. [Ingestion fixtures](../tests/test_dataset.py) cover archive integrity and complete-series validation. [Minimum functionality](experiments/005-minimum-functionality.md), [invariance](experiments/006-forecast-invariance.md) and [directional checks](experiments/007-directional-expectations.md) retain the pinned-base outcomes and declared limits. [Selected-checkpoint results](experiments/008-selected-checkpoint-behaviour.md) separately retain 10 minimum-functionality cases, 70 invariance pairs and 12 directional cases plus the unchanged control passing their declared limits, with weights identity and the interrupted resource adjustment. The combined implementation and evidence were approved and merged in PR #69. | Real data/model checks are distinct from the fast synthetic CI suite. General robustness and interval coverage remain unmeasured. |
| **First-delivery total** | **50** | M1-M3 practices. | Report, slides, EDN annex and reviewed replication version must agree. |

M4-M6 cover the remaining 50 points: system design (15), APIs (10), containers
(5), CI/CD for ML (10), resource monitoring (5), and model monitoring (5).
The [Virtech rehearsal](evidence/virtech-2026-12-12.md) covers alert delivery to
a test receiver and replay of delayed observations. The [published-image
drill](evidence/virtech-release-2026-12-12.md) records the upgrade, deliberate
failure and recovery. Both used the selected checkpoint.

The course rubric is in the supplied lab slides, pages 18, 21-26 and 34-41.
See the current
[Project](https://github.com/orgs/mlops-2627q1-mds-upc/projects/3) for operational
progress; its status fields are updated manually after checks and review.

## M4 system design

The [serving architecture](architecture.md) covers the API, deployment and
request flow. Its evidence includes the [Virtech benchmark](experiments/009-serving-benchmark.md)
and the 9 December API smoke check. [PR #108](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/108)
records the architecture review.

## Engineering decisions for M4-M6

* System design and APIs. [Checkpoint loading](edn/0013-checkpoint-loading.md),
  [component boundaries](edn/0014-serving-architecture.md),
  [API lifecycle](edn/0015-api-model-lifecycle.md),
  [Virtech deployment](edn/0022-virtech-deployment.md) and
  [serving benchmark](edn/0023-serving-benchmark.md).
* Packaging and CI/CD. [Serving container](edn/0016-serving-container.md),
  [release validation](edn/0017-release-validation.md),
  [private image publication](edn/0024-private-image-publication.md),
  [rollback on Virtech](edn/0025-target-local-release-rollback.md) and
  [which results to share](edn/0026-release-evidence.md).
* Monitoring. [Service metrics](edn/0018-service-monitoring.md),
  [replay journal](edn/0019-replay-journal.md), [demand drift](edn/0020-demand-drift.md)
  and [forecast quality](edn/0021-forecast-quality.md).

The team accepted EDN-024 to EDN-026 on Discord. The [12 December record](evidence/virtech-release-2026-12-12.md)
covers the two private images, Pablo's independent pull and the rollback
test. Pablo and Pau also recorded their agreement in
[issue #104](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/104).
On 13 December [Pablo verified all three archives](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/102#issuecomment-7675128082).
[Issue #102](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/102) tracks retention after 12 March 2027.
