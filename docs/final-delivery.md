# Final delivery and release evidence

**Checked 13 December 2026.** The report and slides use the implementation
at [`e14004e`](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/tree/e14004e927c4f15b2521a77f92000d846c58cef3) after the
[Windows](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/122), [replay](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/119)
and [data and training](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/118) fixes.
The [notebook revision](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/106) updated the annex.
The published images and Virtech drill used [`43ffa8b`](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/tree/43ffa8be5495c43eba611893214daa64059deacd) on 12 December.
The build manifest records the document source and the SHA-256 of every
file in the source ZIP.

## Reviewed implementation

| Area | Merged pull requests |
| --- | --- |
| Forecast API, metadata and CPU container | [#86](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/86), [#116](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/116), [#88](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/88) |
| Release checks, publication and evidence | [#87](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/87), [#98](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/98), [#123](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/123) |
| Virtech, benchmark and recovery | [#94](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/94), [#93](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/93), [#99](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/99), [#117](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/117), [#126](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/126) |
| Replay, dashboards and notifications | [#89](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/89), [#90](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/90), [#91](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/91), [#92](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/92), [#100](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/100), [#110](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/110) |
| Architecture diagrams and decision records | [#108](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/108), [#97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97) |

The [CI run on main](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49120540659/attempts/1) recorded
1,180 passed tests, 110 skips and 83% rounded coverage. The same commit passed
[container smoke](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49120540767),
[monitoring configuration](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49120540749),
[workflow checks](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49120540878)
and the [synthetic Alibi scenario](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49120540910).

## Published images on Virtech

[Release validation](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49009274205/attempts/1) retrieved the data
and selected checkpoint from DagsHub. The identity, data and model checks passed.
We used that run for both [v0.1.0-rc.1](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49009637242)
and [v0.1.0-rc.2](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49009878739). The builds have different
digests and the same code, weights and forecast settings.

The [release record](evidence/virtech-release-2026-12-12.md) contains the
full digests and evidence hashes. We verified private GHCR visibility and both
manifests. The Linux amd64 VM pulled each image by digest. Through an SSH tunnel
we checked health, readiness, a forecast and an invalid request on the baseline
(200, 200, 200 and 422). The [rollout command](deployment-release.md) adopted
the running RC1 container. It stopped cleanly in 1.70 seconds. RC2 passed
all four HTTP checks 34.6 seconds after we requested the stop.

We then tried to switch back. We stopped a fresh RC1 container after it
passed readiness and before its first forecast. All four connections failed.
The controller restored the same RC2 container, model and settings. All
four checks passed 65.2 seconds after the request to stop RC2. This
interval bounds the full interruption. The last 31.0 seconds cover
recovery after the failed checks on RC1. The command returned exit code
1 with `failed_recovered` and cleared the pending update. The VM and a
Mac client checked the fixed TAS input before the upgrade, after it and
after recovery. All six responses had the same 48 medians. In his
[independent check](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/128#pullrequestreview-6314811460),
Pablo pulled RC2 by digest with his own account. The image matched the
published digest and source commit. An anonymous manifest request failed.

The three Actions archives expire on 12 March 2027. The source ZIP contains
the release record. Keep the original archives separately for later verification.

## Earlier rehearsal and monitoring

The [12 December rehearsal](evidence/virtech-2026-12-12.md) used two earlier
commits. The manual switch took 42.4 seconds to a verified forecast and a
separate manual restoration took 49.8 seconds. A script then pulled images from
a temporary registry and always restored the baseline after the induced outage.
The baseline served a verified forecast 30.1 seconds after the failed check,
58.0 seconds after the stop request. A clean retry took 29.9 seconds. This
exercise preceded the GHCR rollout.

| Check | Observation | Remaining question |
| --- | --- | --- |
| Serving | The [2 November benchmark](evidence/serving-benchmark-2026-11-02.json) completed 94 forecasts with zero HTTP errors. Both benchmark stops returned exit 137 without a recorded out-of-memory kill. | How much traffic can the published builds sustain? |
| Notifications | [Alertmanager](../monitoring/service/alertmanager.yml) routes alerts to `team-webhook`. In the Virtech rehearsal, a test receiver got `ForecastApiDown` about 110 seconds after the stop and later received its resolution with the same fingerprint. | Does the team's own receiver get both messages? |
| Delayed observations | On Virtech, 120 of 240 steps matched at the first check. All 240 matched at the second and again on retry. One forecast per state was too few for a score. | How does performance change over a longer replay? |
| Forecast quality | The [historical subset](../monitoring/quality/validation-subset.json) recorded 61.25–74.93% coverage for the nominal 80% interval over 30 origins per state. | Which horizons account for the most misses over the full validation block? |
| Drift | The [annual phase adjustment](../monitoring/drift/seasonal-control-2026-12-05.json) raised historical control alarms from 8 to 11 of 30 comparisons. Detecting imposed shifts took 56–112 nominal days. | Which alarms coincide with rising forecast error? |

The [November scenarios](../monitoring/scenarios/local-evidence-2026-11-12.json)
include a failed recovery with a stale Docker port, a slow-request attempt that
returned 503 and the corrected reruns. In the [6 December local outage test](../monitoring/scenarios/docker-outage-reproduction-2026-12-06.json),
the alert fired after 63.62 seconds and cleared after restart. The forecast
returned 200.

## Replication and hand-in

1. Use Annex C for data retrieval. On a clean checkout, run
   `dvc pull -r origin data/raw.dvc split` and fetch the model separately with
   `dvc pull -r origin models/chronos-t5-small-fine-tuned.dvc`. The
   [replication guide](replication.md) gives the checks for each step.
2. Follow the [build guide](delivery/README.md) to reproduce the report and
   source ZIP. Check the build manifest, the [26 entries](edn/README.md)
   in Annex A and the team's contribution statement in Section 1.2.
   The team accepted EDN-024 to EDN-026 on Discord.
3. Check instructor access to the repository and project board, DagsHub data
   and runs, and the private image. A model startup requires the checkpoint
   as well as the image.
4. [Export the 24-slide talk](delivery/slidev/README.md#export-and-verify) from
   the same revision. Pair that PDF with the report for Atenea. Rehearse with
   the Slidev presenter notes and allow 90 seconds for handovers and pauses
   within the 15 minutes.
5. Confirm the deadlines in Atenea. The course schedule lists 14 December at
   23:55 for hand-in and 15 December for the presentation.
