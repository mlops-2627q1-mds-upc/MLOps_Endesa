# Engineering Decision Notebook

Each entry explains a choice we made, the options we considered, who
took part and how we used AI.

| Entry | Date | Milestone | Status |
| --- | --- | --- | --- |
| [EDN-001: Task planning and review](0001-team-workflow.md) | 2026-09-22 | M1 | Working agreement reviewed and merged in PR #4 |
| [EDN-002: Explicit MLflow run records](0002-mlflow-tracking.md) | 2026-10-02 | M2 | Implementation reviewed by Pablo and merged in PR #26 |
| [EDN-003: Bounded validation comparison](0003-validation-comparison.md) | 2026-10-05 | M2 | Windows corrections reviewed; PR #28 merged |
| [EDN-004: Dataset source limits](0004-dataset-source-limits.md) | 2026-10-10 | M1/M2 | Source-scale and positional limits accepted in PR #40 |
| [EDN-005: Forecast energy measurement](0005-energy-measurement.md) | 2026-10-11 | M3 | Implementation reviewed and merged in PR #41 |
| [EDN-006: Required CI checks](0006-required-ci-checks.md) | 2026-10-11 | M5 | Controls verified; documentation merged in PR #43 on 2026-10-17 |
| [EDN-007: Source archive integrity](0007-source-archive-integrity.md) | 2026-10-11 | M3/M2 | Decision and implementation reviewed in PRs #47/#51; combined conflict resolution approved and merged in PR #69 |
| [EDN-008: Data validation](0008-data-validation-design.md) | 2026-10-13 | M3 | GX implementation reviewed and merged in PR #37; repeatable-setup amendment included in approved and merged PR #69 |
| [EDN-009: Minimum functionality](0009-minimum-functionality.md) | 2026-10-14 | M3 | Base-model cases reviewed in PR #57; local-checkpoint extension included in approved and merged PR #69 |
| [EDN-010: Forecast invariance](0010-forecast-invariance.md) | 2026-10-14 | M3 | Base-model cases reviewed in PR #59; local-checkpoint extension included in approved and merged PR #69 |
| [EDN-011: Directional expectations](0011-directional-expectations.md) | 2026-10-14 | M3 | Base-model cases reviewed in PR #58; local-checkpoint extension included in approved and merged PR #69 |
| [EDN-012: Bounded fine-tuning](0012-chronos-fine-tuning.md) | 2026-10-12 | M2/M3 | Experiment records, integration and provenance repair included in approved and merged PR #69 |
| [EDN-013: Making sure the API uses the model we evaluated](0013-checkpoint-loading.md) | 2026-11-11 | M4 | Original entry merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493) |
| [EDN-014: Where to compare forecasts with actual demand](0014-serving-architecture.md) | 2026-11-11 | M4 | Original entry merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493) |
| [EDN-015: Loading the model once when the API starts](0015-api-model-lifecycle.md) | 2026-11-11 | M4 | Original entry merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493) |
| [EDN-016: Keeping the model files outside the Docker image](0016-serving-container.md) | 2026-11-11 | M5 | Original entry merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493) |
| [EDN-017: When to run the tests that need the trained model](0017-release-validation.md) | 2026-11-11 | M5 | Original entry merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493) |
| [EDN-018: What to show when a measurement is missing](0018-service-monitoring.md) | 2026-11-11 | M6 | Original entry merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493) |
| [EDN-019: Resuming a simulation without counting forecasts twice](0019-replay-journal.md) | 2026-11-11 | M6 | Original entry merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493) |
| [EDN-020: Should a change in demand trigger an alert?](0020-demand-drift.md) | 2026-11-11 | M6 | Original entry merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493) |
| [EDN-021: When to show forecast errors on the dashboard](0021-forecast-quality.md) | 2026-11-11 | M6 | Original entry merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493) |
| [EDN-022: Choosing a virtual machine on Virtech](0022-virtech-deployment.md) | 2026-11-11 | M4 | Original entry merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493) |
| [EDN-023: How long does it take to get the first forecast?](0023-serving-benchmark.md) | 2026-11-11 | M4 | Original entry merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493) |
| [EDN-024: How can a teammate tell which version we tested?](0024-private-image-publication.md) | 2026-12-07 | M5 | Accepted. [Two private builds and an independent pull](../evidence/virtech-release-2026-12-12.md#verification-from-two-machines) verified on 12 December. |
| [EDN-025: How do we know the previous version is back?](0025-target-local-release-rollback.md) | 2026-12-07 | M5 | Accepted. [Upgrade and recovery](../evidence/virtech-release-2026-12-12.md#upgrade-and-controlled-failure) tested on Virtech on 12 December. |
| [EDN-026: Which release results do we need to share?](0026-release-evidence.md) | 2026-12-12 | M5 | Accepted. [Three Actions archives](../evidence/virtech-release-2026-12-12.md#from-validation-to-startup) expire on 12 March 2027. |

Dídac Cayuela made the engineering decisions he describes in EDN-013 to
EDN-026. When he was unsure of the options, he asked Codex to research
and compare them. He chose which suggestions to use. For example, he
rejected encryption for the release reports and limited what they
contain. He adopted Pablo Pérez Cano's suggestion to keep them in Actions
for 90 days. Codex wrote and tested code, ran checks and, with Dídac's
authorisation, published the images and ran the Virtech drills. It helped
draft these entries from his instructions and the project records.

Pablo reviewed the [original EDN-013 to EDN-023](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/96)
on 5 December and [approved them in PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493)
on 7 December. The dates in the index are the dates we recorded the
entries. The later results identify when each test took place.

On 13 December 2026, Dídac confirmed that all five team members
(Dídac Cayuela, Pau Adal, Antoni Lopera, Sindri Másson and Pablo Pérez Cano)
had agreed on Discord to adopt the decisions in EDN-024 to EDN-026.
[Pablo](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/104#issuecomment-7675202101) and
[Pau](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/104#issuecomment-7676533458) also recorded their agreement in issue #104.

## Adding an entry

Use the [template](TEMPLATE.md) for a choice with meaningful consequences that
could reasonably have been made differently. Using a prescribed course tool,
finishing a task, or asking AI a routine question does not by itself need an entry.

Keep the rationale specific to this project: the constraint, alternatives, and
trade-off that explain the choice. List the people who took part. For AI-assisted
decisions, name the tool's contribution, the human response, and the assessment.
Keep that account brief and accurate; the decision belongs to the team members.

Conversation links and prompt excerpts are optional. Include them only when they
help explain the decision, and remove personal or sensitive material. A link to
the relevant PR, experiment, or design is often enough supporting evidence.
Keep setup logs and task progress in their issues.

If a decision changes, add a dated amendment or a new entry and link the previous
one. Add each entry to the table above.

## Source

This notebook follows *Engineering Decision Notebook for the MLOps Project*,
v2026.0.2, sections 2-4: [course instructions](https://atenea.upc.edu/pluginfile.php/7268356/mod_resource/content/1/Instruction_EDN_MLOps_v2026.pdf)
and [entry template](https://atenea.upc.edu/mod/folder/view.php?id=5643133).
Atenea may require a course login.
