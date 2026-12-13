---
theme: default
layout: default
title: Electricity demand forecasts
titleTemplate: '%s · MLOps Endesa'
author: Pau Adal, Dídac Cayuela, Antoni Lopera, Sindri Másson and Pablo Pérez Cano
canvasWidth: 1280
aspectRatio: 16/9
colorSchema: light
fonts:
  provider: none
routerMode: hash
transition: fade
duration: 15min
timer: countdown
drawings:
  enabled: false
overviewSnapshots: true
presenter: true
tone: hero
milestone: overview
---

<div class="hero-aura"></div>
<img class="hero-bolt" src="./assets/media/glass-bolt.webp" alt="" />
<div class="hero-copy">
<h1>Electricity<br/>demand forecasts</h1>
<p>Can we trust tomorrow’s forecast?</p>
</div>
<div class="hero-team">
<strong>MLOps Endesa <span>·</span> UPC</strong>
<div>Pau Adal · Dídac Cayuela · Antoni Lopera<br/>Sindri Másson · Pablo Pérez Cano</div>
</div>

<!--
0:00–0:19 · Pause after the opening question.

Imagine you're planning tomorrow's electricity supply for Tasmania. When will demand peak, and how much power will you need? Demand peaked when we expected. Even the top of our forecast range would have left us short.

[Model and intended use](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/MODEL_CARD.md) · [Virtech timings](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/experiments/009-serving-benchmark.md).
-->

---
title: A week of Australian demand
tone: paper geography-slide
milestone: inception
---

<h1>A week of Australian demand</h1>
<p class="intro">Five states, one reading every half hour</p>
<StateDemand/>

<!--
0:19–0:41 · Find Tasmania in purple. Follow the peaks one day apart.

Here's a week of half-hourly readings from five Australian states. Tasmania is the purple line at the bottom. See how the peaks come about a day apart? What if we just used yesterday's readings to predict tomorrow?

[Monash dataset and scale limits](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/DATASET_CARD.md) · [Natural Earth boundaries](https://www.naturalearthdata.com/downloads/50m-cultural-vectors/50m-admin-1-states-provinces/). The chart spans training positions 195360–195695. The archive leaves the physical unit and civil time convention unresolved.
-->

---
title: Why we chose Chronos
tone: ink selection-slide
milestone: recap
---

<h1>Why we chose Chronos</h1>
<ModelSelection/>

<!--
0:41–1:14 · Compare the first and last bars. Lower means less error.

We tested that over a full year. These bars show scaled error. Lower is better. Yesterday's readings scored about one. After fine-tuning Chronos, we got 0.56. It also beat the weekly forecast and the original model. We tracked the data in DVC, logged runs in MLflow and tested how the model responded to changes in demand. Now let's use it.

[Model comparison](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/28e10817abad3bc3ea2dce0da5558f3f72458976/docs/MODEL_CARD.md) · [Behavioural tests](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/28e10817abad3bc3ea2dce0da5558f3f72458976/docs/experiments/008-selected-checkpoint-behaviour.md) · [Serving](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/28e10817abad3bc3ea2dce0da5558f3f72458976/docs/api.md). Test MASE averages five states over 365 daily forecasts per state. The winner beat all three alternatives by more than the 0.0091 validation seed spread. Slide 20 uses a separate 30-day validation sample.
-->

---
title: Forecasting the next 24 hours
tone: paper cooler
milestone: serving
---

<h1>Forecasting the next 24 hours</h1>
<p class="intro">Tasmania · First day of the validation replay</p>
<div class="split forecast-split">
<div class="contract">
<div class="big-stat aqua">512</div><div class="stat-label">half-hour readings in</div>
<div class="contract-rule"></div>
<div class="big-stat grape">48</div><div class="stat-label">half-hour forecasts out</div>
</div>
<ForecastPlot />
</div>

<!--
1:14–1:52 · Trace the change from turquoise to purple. Pause at the first peak.

Here's our day in Tasmania. We gave Chronos 512 readings. You can see the last two days in turquoise. At the dotted line we asked for the next 48 half-hours. The purple line is the median. The shaded band runs from the tenth to the ninetieth percentile. Over many forecasts, we'd expect eight readings in ten to fall inside.

[API contract](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/api.md) · [Replay evidence](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/monitoring/quality/validation-subset.json). First TAS forecast at position 195696, following 512 observations. The same example appears on slides 6, 16 and 17.
-->

---
title: What survives an API restart?
tone: paper cooler
milestone: serving
---

<h1>What survives an API restart?</h1>
<p class="intro">FastAPI serves the forecast. The replay client keeps a copy until it can score it.</p>
<ServiceMap/>

<!--
1:52–2:38 · Follow the two arrows on the left. Then point down to SQLite.

We wanted a forecast as soon as the readings came in. On Virtech, the university's virtual machine, we had one CPU. So one FastAPI worker loads Chronos once and answers requests on demand. If the API restarts, it can reload the model. But we still need the exact forecast we sent hours ago. So we use a separate program to replay historical demand. It saves each forecast in SQLite until the readings arrive. Prometheus checks the service in the meantime. We'll see those charts in Grafana.

[Architecture and alternatives](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/108) · [VM choice](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/edn/0022-virtech-deployment.md) · [Service boundary](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/edn/0014-serving-architecture.md). [Data flow](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/7be9b6ac8341a45b6073fc76e6baed3e16f25770/docs/architecture.md). Each request carries its own history. Service and monitoring tests ran separately. SQLite persists outside the API process.
-->

---
title: From Swagger to a forecast
tone: ink api-slide
milestone: serving
---

<h1>From Swagger to a forecast</h1>
<p class="intro tech-intro"><MediaIcon name="openapi"/><span>GET /metadata identifies the model before we send a forecast request.</span></p>
<ApiExchange/>

<!--
2:38–3:14 · Point to the metadata request, then the upper estimate of 565.5.

Here's the request in Swagger. First we ask which model is loaded. Then we send Tasmania's readings, oldest first, and check that the model ID in the reply matches. Look at step fourteen, seven hours ahead. That's where the median first peaks at 555.3. Remember the upper estimate, 565.5. We'll come back to it.

[Pablo’s review](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/116) · [API contract](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/289b899d9f514d1fb10d0ecaf7b41bc247c47df0/docs/api.md#requests-and-responses). Screenshot from the local Swagger UI at 289b899. We executed the recorded history in Swagger and matched all 144 quantiles to the retained replay within 0.001. The prefilled example in /docs uses a generated history. The state labels the series. All five states share the same model.
-->

---
title: What can go wrong?
tone: paper request-slide
milestone: serving
---

<h1>What can go wrong?</h1>
<p class="intro">A running API can still be unable to serve a forecast.</p>
<ApiChecks/>

<!--
3:14–3:51 · Compare 512 with 511. Finish on the two checks at the bottom right.

What if the last reading hasn't arrived? With 512 values we got a forecast. With 511 we got a 422 before Chronos ran. We also tested what happens when the service itself fails. Missing weights stop it from starting. And a running process can still have no model available. In that case the health check passes, but the readiness check fails.

[API tests](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/7be9b6ac8341a45b6073fc76e6baed3e16f25770/tests/test_api.py) · [Error responses](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/7be9b6ac8341a45b6073fc76e6baed3e16f25770/docs/api.md). The 97 local API tests use fixtures to check validation and the model lifecycle. The two example requests ran separately with the trained checkpoint. Both Virtech versions also rejected 511 inputs in the [12 December run](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/8659909420071de7e6f684aca666052e6906c6b7/docs/evidence/virtech-2026-12-12.md#manual-switches).
-->

---
title: Two versions on Virtech
tone: ink vm-slide
milestone: serving
---

<h1>Two versions on Virtech</h1>
<p class="intro">12 December · Trained Chronos model, same generated test input for both versions</p>
<VirtechResults/>

<!--
3:51–4:23 · Compare the metadata row. Both versions ran the trained model.

On Virtech we tried two versions of the API. We generated one test history so we could give both exactly the same input. Both ran our trained Chronos model. All 48 medians matched. The difference is here. Only the newer API could tell us which model it had loaded.

[Virtech checks](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/8659909420071de7e6f684aca666052e6906c6b7/docs/evidence/virtech-2026-12-12.md#manual-switches) · [Architecture](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/108). Compared 1f10222 with 289b899 on a separate port. Both exposed /metrics. The older image checked on 9 December lacked that endpoint. The 48 medians agree on the same synthetic input. The validation replay addresses accuracy separately.
-->

---
title: Two calls nearly doubled wait time
tone: paper
milestone: serving
---

<h1>Two calls nearly doubled wait time</h1>
<p class="intro">Virtech · 2 November · 20 warm requests per setting in each run</p>
<div class="split latency-split">
<LatencyPlot/>
<div class="throughput"><strong>Throughput</strong><div class="big-stat grape">0.22</div><b>requests per second</b><p>At both settings</p><div class="queue-proposal">We’d queue extra requests on this VM.</div></div>
</div>

<!--
4:23–5:03 · Compare the purple bars, then point to the unchanged throughput.

What if two clients ask at once? In these November tests, with one client, 95 percent of requests finished in about five seconds or less. With two clients, that rose to just over nine seconds. Either way we got about one forecast every four and a half seconds. On this machine we'd queue extra requests. If we needed more forecasts per minute, we'd test a larger machine.

[Two Virtech benchmark runs](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/experiments/009-serving-benchmark.md). All 94 forecasts completed without HTTP errors. The bars use 80 warm requests. Container memory peaked at 1.27 GiB under a 2 GiB limit. These measurements describe the benchmark workload.
-->

---
title: Which files do we verify?
tone: paper cooler packaging-slide
milestone: delivery
---

<h1>Which files do we verify?</h1>
<p class="intro">A different configuration can change the model even when the weights match.</p>
<div class="package-flow">
  <div class="build-inputs">
    <div><MediaIcon name="docker"/><div><h2>Docker image</h2><p>API, CPU libraries and<br/>expected weight hash</p></div></div>
    <div><MediaIcon name="dvc"/><div><h2>DVC checkpoint</h2><p>Weights and settings<br/>mounted read-only</p></div></div>
  </div>
  <div class="merge-lines" aria-hidden="true"><i></i></div>
  <div class="verify-model">
    <h2>Release checks</h2>
    <p>Do the folder and weight hashes both match?</p>
    <div class="hash-outcome"><b>Yes</b><span>Load Chronos</span></div>
    <div class="hash-outcome failed"><b>No</b><span>Stop the release</span></div>
  </div>
</div>

<!--
5:03–5:34 · Follow both arrows into the release checks.

To move the service to another machine we need the Docker image and the model folder. The container can read that folder but can't change it. We tried editing just one setting. The weights still passed their check. The fingerprint DVC keeps for the whole folder changed, so the release check caught it.

[Deployment check](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/43ffa8be5495c43eba611893214daa64059deacd/docs/virtech-deployment.md) · [Changed-configuration test](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/117) · [Virtech](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/d9fa80c26a607953c7762bec6b61f136767d83ef/docs/evidence/virtech-release-2026-12-12.md#from-validation-to-startup). Release preparation verifies the whole DVC directory. The model loader separately checks the SHA-256 of the weights.
-->

---
title: How a release reaches Virtech
tone: ink checks-slide
milestone: delivery
---

<h1>How a release reaches Virtech</h1>
<ReleasePath/>

<!--
5:34–6:21 · Trace the four steps. The two images at the bottom share one commit.

A teammate reviews the pull request and CI runs the tests. Once we merge, we choose which commit to release. In GitHub Actions, all 118 data checks and 23 model cases passed. In one case we raised recent demand and checked that the average forecast rose. Before building, we verify the commit and the validation archive. A mismatch stops publication. We published two images from the same commit. We tested both on Virtech. A teammate also pulled the second image independently and checked its fingerprint.

[Integrated CI](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49120540659) · [Release validation](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49009274205) · [Both builds](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/d9fa80c26a607953c7762bec6b61f136767d83ef/docs/evidence/virtech-release-2026-12-12.md). [Publication](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/7be9b6ac8341a45b6073fc76e6baed3e16f25770/docs/image-publication.md). On 12 December, CI for 43ffa8b had 1,153 passes and 110 skips. All 118 data checks and 23 model cases passed. Actions keeps the archives for 90 days. The 13 December CI run on e14004e had 1,180 passes, 110 skips and 83% coverage. Both releases used 43ffa8b.
-->

---
title: Automatic rollback
tone: ink rollback-slide
milestone: delivery
---

<h1>Automatic rollback</h1>
<p class="intro">Both versions share one port. A switch briefly interrupts service.</p>
<div class="rollout">
<div class="roll-step"><span class="step-symbol">■</span><h2>Stop the old API</h2><p>Keep the image and weights.</p></div>
<b class="roll-arrow">→</b>
<div class="roll-step"><span class="step-symbol new">▶</span><h2>Start the new API</h2><p>Test a forecast.</p></div>
<div class="fork"><span></span></div>
<div class="outcomes"><div><b class="good">Forecast succeeds</b><span>Keep the new version.</span></div><div><b class="warn">Forecast fails</b><span>Restore the old version.<br/>Test another forecast.</span></div></div>
</div>

<!--
6:21–6:45 · Follow the lower branch after the incoming API starts.

Both versions use the same port, so the switch briefly interrupts service. What if the new version says it's ready and then crashes before its first forecast? We stopped it right there to see whether the controller could bring the previous version back on its own.

[Release controller](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/43ffa8be5495c43eba611893214daa64059deacd/docs/deployment-release.md) · [Controlled failure](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/d9fa80c26a607953c7762bec6b61f136767d83ef/docs/evidence/virtech-release-2026-12-12.md#upgrade-and-controlled-failure). The controller first accepted RC2. We then deliberately stopped a fresh RC1 instance after readiness and before the forecast check. Both images came from the same commit. The test used a separate port on Virtech.
-->

---
title: Recovery on Virtech
tone: paper cooler switch-slide
milestone: delivery
---

<h1>Recovery on Virtech</h1>
<p class="intro">12 December · Two published images built from the same code</p>
<SwitchTimes/>

<!--
6:45–7:21 · Read the top bar first. Start the second clock at the failed check.

A clean switch took about 35 seconds, including the checks. On the way back, the check failed 34 seconds in. The controller restored the working version and finished checking it 31 seconds later. That's 65 seconds in total. Both images gave the same predictions, so we also checked the container ID and the image digest to prove we had RC2 back.

[VM timeline](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/d9fa80c26a607953c7762bec6b61f136767d83ef/docs/evidence/virtech-release-2026-12-12.md#upgrade-and-controlled-failure) · [Two clients](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/d9fa80c26a607953c7762bec6b61f136767d83ef/docs/evidence/virtech-release-2026-12-12.md#verification-from-two-machines). The controller restored the exact RC2 container, configuration and checkpoint. The two clocks run from the stop request to the last HTTP check. This bounds the interruption on the test port. The six successful responses used the same generated input.
-->

---
title: Chronos under load
tone: paper dashboard-slide
milestone: monitoring
---

<h1>Chronos under load</h1>
<p class="intro tech-intro"><MediaIcon name="grafana"/><span>Grafana · 36 forecasts on recorded demand · Local two-CPU container</span></p>
<RunDashboard/>

<!--
7:21–7:48 · Follow the dip in CPU use and compare it with memory below.

Would we spot a failure just by looking at CPU use? Here's a healthy run on a local machine with two cores. Of 36 successful requests, 27 came in two bursts. In between, CPU use fell almost to zero. Memory barely changed. Chronos was still loaded, just waiting for work.

[Service queries](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/monitoring/service/grafana/dashboards/service.json). On 11 December, one successful request preceded the bursts. The first burst had 11 successful requests and the second had 16. Eight more followed. Five-second Prometheus samples and a 20-second CPU rate produced these Grafana panels. Peak process RSS and peak Virtech container memory measure different things.
-->

---
title: Who received the alert?
tone: paper dashboard-slide
milestone: monitoring
---

<h1>Who received the alert?</h1>
<p class="intro tech-intro"><MediaIcon name="prometheus"/><span>Local Grafana trace · Prometheus waits one minute before firing.</span></p>
<RunDashboard availability/>

<!--
7:48–8:30 · Follow the red section in Grafana. The webhook below is a separate test.

So Prometheus checks whether the API answers. We stopped it locally. After a one-minute wait the alert fired, 64 seconds after the stop. After restarting, we got a forecast back in 15 seconds. On Virtech a test receiver got the alert after 110 seconds, then the all-clear. Our own channel still needs that test. Before calling it fixed, we'd check readiness and send a forecast. But how do we know if the forecast is any good?

[Virtech webhook receipts](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/8659909420071de7e6f684aca666052e6906c6b7/docs/evidence/virtech-2026-12-12.md#outage-and-recovery) · [Alert routing](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/a01c3d3f5d3b6e6873fb2cab7437fdedaee860a1/docs/monitoring-service.md#alerts-and-checks). The local clocks measure alert firing and restart to forecast. The Virtech clock measures stop to receipt. Both notifications shared one fingerprint. The temporary receiver was inside the test network. The original service stayed up.
-->

---
title: Did we catch the peak?
tone: paper cooler match-slide
milestone: monitoring
---

<h1>Did we catch the peak?</h1>
<p class="intro tech-intro"><MediaIcon name="sqlite"/><span>Tasmania · We simulated a two-hour delay in receiving the readings.</span></p>
<DelayedMatch/>

<!--
8:30–8:57 · Seven hours to the peak, two more for the reading to arrive.

Remember the upper estimate of 565.5? Seven hours after our forecast, demand in Tasmania peaked at 570. We replayed historical data with a two-hour delay, as if readings were arriving late. So it took nine hours to discover we'd underestimated the peak.

[Replay clock and matching](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/replay.md) · [Quality consumer](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/forecast-quality.md). Recorded origin 195696, target 195709, release 195714. Delay is simulated. All offsets are nominal half-hours. Actual demand and the forecast both peaked at step 14.
-->

---
title: Half the readings missed the band
tone: paper cooler review-slide
milestone: monitoring
clicks: 1
---

<h1>Half the readings missed the band</h1>
<p class="intro">Tasmania · First day of the validation replay</p>
<div class="split forecast-split reveal-split">
<ForecastPlot observed/>
</div>

<!--
8:57–9:33 · Advance once for step 26 and again for slide 18.

The orange dot is that peak. Follow the teal line up to it. For the first fifteen half-hours, every reading came in above the band. At step 26 it's the other way around. Demand fell to 426, about ten below the lower edge. Only 24 of the day's 48 readings were inside. Was this an unusual day?

[Selected-model replay](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/monitoring/quality/validation-subset.json). Day one had 15 above, 9 below and 24 inside, counting both boundaries. Step 26 measured 426.3 against a lower bound of 436.3. The interactive chart uses stored readings and works offline. Press Escape to return focus to slide navigation.
-->

---
title: When can we show an error score?
tone: paper cooler gate-slide
milestone: monitoring
---

<h1>When can we show an error score?</h1>
<p class="intro">Virtech replay · Five states × 48 half-hours · One forecast per state</p>
<ReplayGate/>

<!--
9:33–10:05 · Compare 240 matches on the left with one dot on the right.

On Virtech we replayed one forecast for each state. Five states times 48 steps gave us 240 readings to match. Eventually we matched every one. But for step fourteen in Tasmania, how many examples did we have? Just one. We set the minimum at 30, so the dashboard left that score blank.

[Recorded replay counts](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/8659909420071de7e6f684aca666052e6906c6b7/docs/evidence/virtech-2026-12-12.md#delayed-observations) · [Matching rules](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/07f71ca3731a101468aef74300813a8fd2390e7d/docs/forecast-quality.md). At replay positions 195724 and 195748 the journal had 120 and 240 matches. All 240 state and horizon pairs had too few samples. The next chart uses a separate 30-day validation replay.
-->

---
title: A month of daily peaks
tone: paper
milestone: monitoring
---

<h1>A month of daily peaks</h1>
<p class="intro">Tasmania · 30 daily forecasts matched to 1,440 readings</p>
<PeakHistory/>

<!--
10:05–10:29 · Follow the two lines to day 29.

So we replayed 30 days. Each dot is one day's peak in Tasmania. On day 29, Chronos predicted a high of about 536. Demand only reached 441. Would we have done better just using yesterday's readings?

[Daily replay](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/monitoring/quality/validation-subset.json). We took the two maxima independently on each day and checked all 1,440 readings against the recorded validation data. The day 29 gap was the largest absolute daily peak difference in this 30-day Tasmania sample.
-->

---
title: Lower error in all five states
tone: paper error-slide
milestone: monitoring
---

<h1>Lower error in all five states</h1>
<p class="intro">Mean absolute scaled error over 30 validation days · Lower is better</p>
<PointErrorPlot/>

<!--
10:29–10:59 · Compare the two markers for New South Wales, then scan down the rows.

Here's the same comparison we started with, this time on 30 validation days. The diamonds show the error for yesterday's readings. The dots show the error for Chronos. We scaled both using each state's training data. In New South Wales we roughly halved the error. Chronos came out ahead in every state. How about the band?

[Scoring protocol](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/forecast-quality.md) · [Per-state results](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/monitoring/quality/validation-subset.json). MASE divides mean absolute error by the in-sample mean absolute weekly difference. Both methods use identical observations. The comparator uses lag 48, the training scale lag 336.
-->

---
title: 66.6% fell inside the 80% band
tone: paper coverage-slide
milestone: monitoring
---

<h1>66.6% fell inside the 80% band</h1>
<CoveragePlot/>

<!--
10:59–11:29 · Compare each state with the dashed line. Point to the count above the band.

We expected the band to cover eight readings in ten. Even in New South Wales, our best result, it covered about three quarters. Across all five states we missed one reading in three. For someone planning supply, the worrying ones are the 1,060 times demand went above the upper estimate.

[Counts by state](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/c58a3bbfefd655135a6c6d323631fdfa0a3f516a/docs/delivery/slidev/data/coverage.json). The interval is inclusive. There were 1,348 readings below the band and 1,060 above it. This is a 30-day validation subset, with 1,440 matched steps per state. The 80% figure comes from the quantiles.
-->

---
title: Does drift mean we should retrain?
tone: ink drift-slide
milestone: monitoring
---

<h1>Does drift mean we should retrain?</h1>
<p class="intro">Alibi Detect · Six eight-week windows per state compared with the training data</p>
<DriftWindows/>

<!--
11:29–12:08 · Find Queensland in windows three and four on both sides.

Could changing demand patterns affect the forecasts? We tested for drift by comparing eight weeks of readings at a time with the training data. Adjusting for seasonal changes took us from eight alerts to eleven. Only six appeared in both analyses, including these two in Queensland. Would we retrain? First we'd check the data feed and see whether forecast errors actually grew in Queensland during those same weeks.

[Window-by-window results](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/monitoring/drift/seasonal-control-2026-12-05.json) · [Drift decision](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/edn/0020-demand-drift.md). No shift was injected. The annual profile used nine earlier training years. The historical alarms have unknown causes. Eight weeks of data are needed for one detection window.
-->

---
title: Second delivery requirements
tone: paper cooler requirements-slide
milestone: overview
---

<h1>Second delivery requirements</h1>
<DeliveryRequirements/>

<!--
12:08–12:56 · Start with partial logging. Compare the measured and proposed columns.

So how much of the second delivery is working? We can serve forecasts, switch versions and monitor the service. Logging is partial. If you call the API directly, the replay client has no record of your forecast. The limits on the right are proposals. Both November runs came in under 5.75 seconds with one client. We still need to retest RC2. For recovery we proposed separate limits for the whole switch and for the time after a failure.

[Requirements](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/80ad4e6e75e7dcc82ba1d981340911c6ea1655eb/docs/requirements.md) · [Proposals](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/132) · [Recovery](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/d9fa80c26a607953c7762bec6b61f136767d83ef/docs/evidence/virtech-release-2026-12-12.md). FR-14 covers replay traffic only. NFR-7 uses two earlier warm runs. NFR-12 measures through verification. NFR-17 calls for checking coverage and width on all 365 validation days before setting a target. NFR-9 proposes loopback and SSH without an API token for the demo.
-->

---
title: Can we trust the forecast?
tone: ink closing
milestone: overview
---

<img class="closing-loop" src="./assets/media/glass-loop.webp" alt="" />
<h1>Can we trust<br/>the forecast?</h1>
<ForecastDecision/>

<!--
12:56–13:30 · Pause after the question. End on what you would do in Tasmania.

Would we use Chronos for tomorrow's demand? Yes. It beat yesterday's readings in all five states. Would we plan capacity around its upper estimate? In Tasmania, that would have left us short. Across all five states, demand went above that line nearly fifteen percent of the time. We expected ten. We'd check a full year of forecasts before deciding how much extra capacity to allow.

[Replay counts](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/c58a3bbfefd655135a6c6d323631fdfa0a3f516a/docs/delivery/slidev/data/coverage.json) · [Independent pull](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/128#pullrequestreview-6314811460). For a calibrated 90th percentile, about 720 of 7,200 readings would exceed it. Here 1,060 did. Capacity planning is a hypothetical use.
-->
