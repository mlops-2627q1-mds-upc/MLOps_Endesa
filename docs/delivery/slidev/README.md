# Electricity demand forecasts

This is the interactive presentation for [#85](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/85). It follows one Tasmania forecast from the API request to the moment the actual peak becomes known. The 24 slides allow 13 minutes 30 seconds of speech and 90 seconds for handovers and pauses. Submit the PDF exported here alongside the report. The report builder also produces a separate 16-slide Beamer version.

## Review with Slidev

From the repository root, use Node 22.12 or later and npm.

```sh
cd docs/delivery/slidev
npm ci
npm run dev
```

Open the local address Slidev prints. Slide 3 recaps M1–M4 and slide 23 compares evidence with proposals from [#132](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/132). The presenter view includes a timer, speaking notes and source links. The audience can follow the slides without opening any external sites.

On slide 17 advance once to move the dot from step 14 to step 26 and again to go to slide 18. Both windows follow those two steps. In the audience window you can also click a point or focus the chart and use the arrow keys to explore. Escape returns focus to the deck. The PDF shows the peak on slide 16 and step 26 on slide 17.

## Export and verify

Run these commands from the Slidev folder. The first builds a self-contained HTML file. The second opens the file offline in Chromium and checks navigation, image loading and timing.

```sh
npm run offline
npm run check
npm run export
npm run notes
```

Open `Endesa-forecast-service.html` to present offline. The PDF files are `Endesa-forecast-service.pdf` and `Presenter-notes.pdf`. These local exports are ignored by Git. To mark a review copy, run `node scripts/draft.mjs Endesa-forecast-service.pdf draft.pdf`.

To use an existing Chrome or Chromium installation, set `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1` before installing and export `CHROMIUM_PATH` with the browser executable path. The check and notes commands read that variable. Pass it to Slidev with `npm run export -- --executable-path "$CHROMIUM_PATH"`.

Edit the slides and notes in [slides.md](slides.md), the charts in [components](components) and the layout in [style.css](style.css). The figures use local chart inputs in [data](data). No model, VM or dataset download is needed for review.

## Figures and credits

The map shows the five states in the Australian demand dataset. Its boundaries come from [Natural Earth 1:50m](https://www.naturalearthdata.com/downloads/50m-cultural-vectors/50m-admin-1-states-provinces/). The adjacent chart draws the final seven training days for each state, with 336 half-hourly readings per line on a common scale. The chart values are rounded to the nearest ten source units. The Tasmania history and observed readings are rounded to one decimal place. These are extracts for plotting from the [Monash Australian electricity demand archive](https://zenodo.org/records/4659727), derived from tsibbledata under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [dataset card](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/28e10817abad3bc3ea2dce0da5558f3f72458976/docs/DATASET_CARD.md) for attribution and limits on units and timing.

Slide 3 uses the [model card](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/28e10817abad3bc3ea2dce0da5558f3f72458976/docs/MODEL_CARD.md) and [model tests](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/28e10817abad3bc3ea2dce0da5558f3f72458976/docs/experiments/008-selected-checkpoint-behaviour.md). The four bars show mean absolute scaled error on the test year, averaged across five states with 365 daily forecasts per state. Slide 20 revisits the daily baseline on the first 30 validation days.

The day-ahead Tasmania charts use the first validation forecast, at origin 195696, in the team's retained 30-origin replay. The visible context is the preceding 96 readings from the 512-value input. The example on slide 6 shows the first two values and the last value of that request, rounded to one decimal place. The Swagger screenshot comes from the [API used for the Virtech check](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/289b899d9f514d1fb10d0ecaf7b41bc247c47df0/docs/api.md). During a local Swagger session, the selected Chronos checkpoint returned all 144 quantiles within 0.001 of the stored results. Removing the last reading produced HTTP 422. The first 48 validation targets match the selected-model forecast by state, origin and horizon. At step 14 both the observed and median series peaked. The four-step delay in releasing observations to the monitor is simulated. The actual demand readings are historical. Counting targets inside the inclusive p10–p90 interval gives 24 of 48 on day one, with 15 above and nine below.

The five-state results use the [published validation summary](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/monitoring/quality/validation-subset.json). The error chart compares the model median with the previous day's value on the same observations. The [chart data](data/coverage.json) show 4,792 readings inside the interval, 1,348 below and 1,060 above. We counted misses on each side with the [replay query](../../forecast-quality.md#how-often-did-demand-exceed-the-upper-estimate) on the same observations. The coverage chart compares the recorded share inside the interval with the nominal 80%. This monitoring sample covers the first 30 validation days. The full model evaluation has a different scope.

The month-long Tasmania chart uses the team's retained selected-model replay. For each of its 30 daily origins it plots the highest median forecast and the highest released observation. All 1,440 observations were checked against the DVC validation file. The physical unit is unresolved for this archive, so all demand plots use the stored scale.

The latency comparison uses the [two Virtech runs](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/experiments/009-serving-benchmark.md). These ran the selected model using a fixed synthetic Tasmania history, which kept the input constant between concurrency settings.

The [12 December Virtech record](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/8659909420071de7e6f684aca666052e6906c6b7/docs/evidence/virtech-2026-12-12.md) documents the two API versions, recovery, webhook and delayed observations. The charts use the retained run summaries in `data/virtech.json`. Both versions used the same selected model. The fixed input for the switch test was generated so that a change in the API could be isolated. All 48 medians matched. Slide 8 compares those API versions. The webhook on slide 15 was a temporary receiver.

Slide 7 separates two recorded requests from the local API suite. Run `uv run pytest -q tests/test_api.py` at the repository root to repeat the 97 checks. They use fixtures to exercise validation, startup, readiness and inference failures. The trained checkpoint ran separately for the request examples and the Virtech trials.

Slide 18 follows a separate replay of one origin against recorded data. All 240 forecasts eventually had observations, giving one example per state and step. A score needs at least 30. Slides 19–21 use the longer replay. The notes for slide 11 distinguish the [13 December CI run](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49120540659) on `e14004e` from the [12 December release validation](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49009274205) on `43ffa8b`. The two [published builds](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/d9fa80c26a607953c7762bec6b61f136767d83ef/docs/evidence/virtech-release-2026-12-12.md) kept the code, checkpoint and forecast settings fixed. Slide 13 measures time from the controller’s stop request through the final HTTP check. The normal switch took 34.6 seconds. The failure drill took 65.2 seconds, including 31.0 seconds after the failed check.

Slide 23 follows the [requirements proposal](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/80ad4e6e75e7dcc82ba1d981340911c6ea1655eb/docs/requirements.md). FR-14 is partly met because the replay client only journals its own traffic. The one-client p95 measurements predate RC2. The proposed limit is 5.75 seconds. The next recovery drill would check 90 seconds from the stop request and 45 seconds from fault detection. For the demo, the proposal keeps SSH access without an API token. The coverage target remains open pending a full validation year. The [independent pull](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/128#pullrequestreview-6314811460) confirmed RC2 access. The outage alert and resolution reached a test receiver.

Slide 24 counts every half-hour reading across five states in the 30-day replay. Demand exceeded the 90th percentile 1,060 times out of 7,200 (14.7%). A calibrated upper estimate would give about 10%. The capacity example illustrates how to use that comparison. The team would need a longer evaluation to set a margin.

The resource and outage panels are original Grafana captures from the 11 December local run. The API loaded the selected checkpoint, verified its SHA-256, and served 512-reading histories from the DVC training and validation data for all five states. The CPU and resident-memory panels span the same two request bursts and the pause between them. The outage panel shows the API and alert during a controlled stop and restart. Prometheus scraped and evaluated the team's one-minute alert rule every five seconds. The CPU series uses a 20-second rate. The process memory series and the Virtech container high-water measurement have different scopes.

The dashboard definition is in `data/monitoring-panels.json`. The requests, time windows, plotted samples, checkpoint hash, source commit and response counts are in `data/chronos-monitoring.json`. The clock in the Grafana captures is UTC. Each drift matrix compares the same 30 state windows. The charts draw on the [two historical drift comparisons](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/monitoring/drift/seasonal-control-2026-12-05.json). Check the [Virtech release drill](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/103) before changing any delivery claim.

Codex prepared the slide design, glass artwork, chart components and speaker notes from the team's recorded work. The [DVC logo](https://github.com/iterative/dvc.org/blob/2a62c5044a8b23c6871869519ea94fe3a9372dbf/static/logos/dvc.svg) comes from the DVC project. Other technology logos are distributed by [Devicon](https://github.com/devicons/devicon/tree/v2.17.0/icons) and belong to their respective projects. Inter and Space Grotesk use the SIL Open Font License. License files are in `assets/media/`.
