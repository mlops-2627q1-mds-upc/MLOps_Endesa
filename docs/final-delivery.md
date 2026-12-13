# Final delivery and release evidence

**Draft.** The 7 December implementation reference is
[`main` at `1f10222`](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/tree/1f10222105a88f40be98ffe0f0c097376fa86c66).
The report and presentation refer to this commit.
[PR #101](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/101)
contains the original delivery draft.
[PR #111](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/111)
revises the report source and its diagrams. The build manifest records the
document source separately. The team still needs to agree on one hand-in
source and the release freeze.

## Reviewed implementation

| Area | Merged pull requests |
| --- | --- |
| Forecast API and CPU container | [#86](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/86), [#88](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/88) |
| Release validation and publication | [#87](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/87), [#98](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/98) |
| Virtech serving, benchmark and rollback | [#94](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/94), [#93](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/93), [#99](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/99) |
| Replay, monitoring and scenario evidence | [#89](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/89), [#90](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/90), [#91](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/91), [#92](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/92), [#100](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/100) |
| Engineering Decision Notebook | [#97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97), EDN-013–023 |

The [CI run on `main`](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/47864901526) recorded
1,044 passed, 109 skipped and 82% rounded coverage. The same commit passed
[container smoke](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/47864901735),
[monitoring configuration](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/47864901722),
[workflow semantics](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/47864901757) and the
[synthetic Alibi scenario](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/47864901631).
These jobs used fixture and synthetic inputs. The separate selected-model
release validation passed on 16 November at `01984a4`. The frozen release
commit needs its own run. [Actions run, attempt 1][historical-validation]

Pablo Pérez Cano approved the API discovery changes at `289b899`. He started
the API with the selected checkpoint, used `/metadata` and the complete request
example in `/docs`, and confirmed the opt-in [FR-11 parity check](requirements.md#serving)
passed. This review covers the PR source. Independent startup and Virtech
checks of the published image are pending. [PR #116 review][api-parity-review]

## Runtime evidence

On 12 December a clean checkout of `1f10222` passed
[`src.release_validation --pull`](release-validation.md) with an empty DVC
cache. Retrieval and all checks took 136 seconds locally. The six artifact
identities matched. All 118 data checks, 10 minimum-functionality cases,
12 directional cases and the unchanged control passed. This run covers
the December reference commit. The release workflow needs the final SHA.

| Check | Observation | Remaining evidence |
| --- | --- | --- |
| Serving | The historical [VM benchmark](experiments/009-serving-benchmark.md) completed 47 forecasts in each of two runs with zero HTTP errors. Both benchmark stops returned exit 137 with no OOM recorded. | Startup by an independent reader and clean stop, rollout and rollback on Virtech with the published image. |
| Service monitoring | The [December Docker outage rerun](../monitoring/scenarios/docker-outage-reproduction-2026-12-06.json) used a fresh synthetic fixture locally. The alert fired after 63.62 seconds, cleared after restart and the forecast returned HTTP 200. | Verify the published service and delivery to the team from Virtech. The [proposed webhook route](architecture.md#open-requirements-and-automation) covers service alerts. The slow-request scenario recorded a histogram observation without a latency alert. |
| Forecast quality | The [historical subset](../monitoring/quality/validation-subset.json) recorded 61.25–74.93% coverage for the nominal 80% interval, over 30 origins per state. | Full-block calibration and agreed quality policy. |
| Drift | The [annual phase comparison](../monitoring/drift/seasonal-control-2026-12-05.json) raised historical control alarms from 8 to 11 of 30 state-windows. First detections of declared historical shifts took 56–112 nominal days and some windows were missed. | Investigate the control alarms and assess the detector on a longer replay. |

The [serving architecture](architecture.md#deployment-view) records a 9 December
smoke check of the locally built candidate on Virtech. The forecast succeeded
and `/metrics` returned 404. In a [separate test on 12 December][virtech-check]
we switched between two locally built images with the selected model. The first
candidate forecast took 42.4 seconds from the stop request. In a second run we
stopped the new container before its first forecast and restored the baseline
by hand. The same 48 medians came back after 49.8 seconds.

Prometheus and the Grafana data source showed the outage and recovery. The
test receiver got both notifications. We also replayed one validation origin
for all five states. At the final clock all 240 steps matched and repeating
the command left the counts unchanged.

The [original local scenario records](../monitoring/scenarios/local-evidence-2026-11-12.json)
include a failed recovery with a stale Docker port and a slow-request attempt that
returned 503. They also retain the corrected reruns.

## Replication and review

Use the pinned implementation and the exact head of the report PR. The
[replication guide](replication.md) gives local checks and artifact retrieval.
The [artifact build guide](delivery/README.md) rebuilds the report, slides and
source ZIP offline. The PDF includes the tracked EDN entries, and the build
counts the pages before the annexes separately.

Verify access from the reviewers' own accounts for GitHub/Project, DagsHub
DVC/MLflow and private GHCR. A second operator needs both the image and the
selected checkpoint. The seasonal comparison reconstructed the two processed
blocks from the pinned archive and checked their DVC hashes after remote
retrieval failed.

## Remaining delivery checklist

1. Agree on the hand-in source and private GHCR first-publication policy
   ([#104](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/104)).
   Integrate the API contract changes from [PR #116][api-contract-pr] and
   include the shared deployment lock and full checkpoint verification
   ([#112](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/112))
   in the reviewed source before freezing it.
2. **Before validating or publishing the release**, test both workflows with
   fixtures on success and controlled failure. Keep the full evidence private
   from creation and check that public logs and files contain only approved
   content. Verify a teammate can retrieve and check the evidence and an
   outside account cannot
   ([#107](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/107)).
   Agree on a durable team-only archive for the original bundles and receipts
   beyond the 14-day Actions retention period
   ([#102](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/102)).
3. Run [bounded validation](release-validation.md) on the frozen `main` commit
   with authenticated DVC retrieval and selected-model checks. Keep the
   successful run attempt and artifact identity. Revalidate if the commit moves.
4. [Publish](image-publication.md) the private GHCR image at the validated SHA.
   Verify private metadata and bind the digest to the manifest. Have a second
   operator retrieve and verify the archived evidence, pull the image by digest
   and start the selected checkpoint on native Linux amd64. Use the documented
   request example and confirm `/metadata` and `/forecast` report the same
   checkpoint and sampling settings.
5. With authorized UPC/VPN access, follow the [Virtech runbook](virtech-deployment.md)
   and [transaction runbook](deployment-release.md) for
   [#103](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/103).
   Adopt a running, independently verified schema-2 baseline. The historical
   schema-1 candidate is ineligible. Deploy a fresh slot, record the baseline
   stop (exit 0, no OOM, within 20 seconds) and bound the interruption with
   stop, start and first verified forecast times. Run the failure drill on
   another fresh slot. Expect automatic restoration, `failed_recovered` and
   exit 1. Use `recover` only if `state.pending` remains set. Retain the
   restored forecast and target monitoring receipts.
6. Complete the EDN and final team contribution assessment. Review the rebuilt
   files and rehearse the 15-minute talk. Confirm instructor access and the dates
   in Atenea. The supplied schedule lists 14 December at 23:55 for the report
   and 15 December for the presentation.

[api-contract-pr]: https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/116
[api-parity-review]: https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/116#pullrequestreview-6312648607
[historical-validation]: https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/43846769820/attempts/1

[virtech-check]: https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/3881655be84aee2c902961e67272c7035f4ffb54/docs/evidence/virtech-2026-12-12.md
