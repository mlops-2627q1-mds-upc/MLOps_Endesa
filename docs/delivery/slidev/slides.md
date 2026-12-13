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
0:00–0:20 · Pause after the opening question.

Suppose you're planning for tomorrow's electricity demand in Tasmania. When will demand peak, and how high could it go? Our model picked the right half-hour. Even so, demand rose above the top of its forecast range.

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
0:20–0:43 · Find Tasmania in purple. Follow the peaks one day apart.

Here's a week of electricity demand in five Australian states. We have a reading every half hour. Tasmania is the purple line at the bottom. Notice how the peaks repeat. How well could we do just by using yesterday's readings?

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
0:43–1:18 · Compare the first and last bars. Lower means less error.

Repeating yesterday gave us an average scaled error of about one. Lower is better. Fine-tuned Chronos brought it down to 0.56. It also beat the original model and the weekly forecast. We tracked the data in DVC and the training runs in MLflow. We checked how the model responded when demand changed. That’s the model we put behind our API. Let’s try one day in Tasmania.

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
1:18–1:59 · Trace the change from turquoise to purple. Pause at the first peak.

We gave Chronos 512 readings. You can see the last two days in turquoise. At the dotted line we cut off the history and asked it to predict the next 48 half-hours. That's a full day. The purple line is the median forecast. The shading shows the range between the tenth and ninetieth percentiles. Over many forecasts, we'd expect about eight readings in ten to fall inside it.

[API contract](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/api.md) · [Replay evidence](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/monitoring/quality/validation-subset.json). First TAS forecast at position 195696, following 512 observations. The same example appears on slides 6, 16 and 17.
-->

---
title: One worker on a single CPU
tone: paper
milestone: serving
---

<h1>One worker on a single CPU</h1>
<p class="intro">Each request carries its own history. FastAPI loads Chronos once.</p>
<div class="architecture">
<div class="client-node"><div class="terminal-mark" aria-hidden="true">›_</div><strong>Client</strong><span>State + history</span></div>
<div class="exchange"><span>POST /forecast</span><b>→</b><b>←</b><span>48 forecast steps</span></div>
<div class="vm-shell">
<div class="vm-title"><strong>FIB Virtech</strong><span>1 vCPU · 3,936 MiB RAM</span></div>
<div class="runtime"><div><MediaIcon name="fastapi"/><strong>FastAPI</strong></div><b>→</b><div><MediaIcon name="pytorch"/><strong>Chronos<small>PyTorch</small></strong></div></div>
<div class="mount"><MediaIcon name="docker"/><span>Docker · Weights mounted read-only</span></div>
</div>
</div>

<!--
1:59–2:42 · Trace the request to Chronos and the reply back to the client.

We wanted people to be able to ask for a forecast as soon as they had the readings. That's why we chose a web service over a nightly batch job. We ran it on Virtech, the university's virtual machine. It had one CPU, so we used a single FastAPI worker. It loads Chronos once and keeps it in memory. Each request includes its own history. A separate program saves the forecasts and checks them when the readings come in.

[Architecture and alternatives](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/108) · [VM choice](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/edn/0022-virtech-deployment.md) · [Service boundary](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/edn/0014-serving-architecture.md). The selected 20 GiB template fit the 24 GiB disk quota. A 30 GiB alternative exceeded it.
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
2:42–3:23 · Point to the metadata request, then the upper estimate of 565.5.

This is Swagger. You can try the API here without opening the code. First we ask which model is running and how many readings it expects. Then we send Tasmania's readings, oldest first. The response gives us the same model ID we just looked up. Look at step fourteen, seven hours ahead. The median peaks at 555.3. The top of the band is 565.5. That's the number we'll check against the actual peak.

[Pablo’s review](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/116) · [API contract](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/289b899d9f514d1fb10d0ecaf7b41bc247c47df0/docs/api.md#requests-and-responses). Screenshot from the local Swagger UI at 289b899. We executed the recorded history in Swagger and matched all 144 quantiles to the retained replay within 0.001. The prefilled example in /docs uses a generated history. The state labels the series. All five states share the same model.
-->

---
title: What if one reading is missing?
tone: paper request-slide
milestone: serving
---

<h1>What if one reading is missing?</h1>
<p class="intro tech-intro"><MediaIcon name="pytest"/><span>We removed the last reading and sent the request again.</span></p>
<div class="request-comparison">
<div class="request-case"><div class="history-size"><b>512</b><span>readings</span></div><b class="case-arrow" aria-hidden="true">→</b><div class="request-result"><b>200</b><span>48 forecast steps returned</span></div></div>
<div class="request-case short"><div class="history-size"><b>511</b><span>readings</span></div><b class="case-arrow" aria-hidden="true">→</b><div class="request-result"><b>422</b><span>Invalid history length</span></div></div>
</div>

<!--
3:23–3:49 · Compare the two input lengths before pointing to the response codes.

What if the last reading hasn't come in yet? With 512 values we got a forecast. We took one away and sent the request again. This time the API returned error 422 and told us the history was too short. It caught the problem before running Chronos.

[API tests](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/289b899d9f514d1fb10d0ecaf7b41bc247c47df0/tests/test_api.py) · [Error responses](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/289b899d9f514d1fb10d0ecaf7b41bc247c47df0/docs/api.md). The local requests used the real checkpoint. Both Virtech versions also rejected 511 inputs in the [12 December run](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/8659909420071de7e6f684aca666052e6906c6b7/docs/evidence/virtech-2026-12-12.md#manual-switches).
-->

---
title: Two versions on Virtech
tone: ink vm-slide
milestone: serving
---

<h1>Two versions on Virtech</h1>
<p class="intro">12 December · Same Chronos checkpoint and fixed synthetic TAS history</p>
<VirtechResults/>

<!--
3:49–4:23 · Compare the last row across the two versions.

On Virtech we tried two versions of the API. We generated one test history so we could send exactly the same input to both. Each used our trained Chronos model. Both reported metrics and gave us the same 48 medians. See the 404 at the bottom? The first version didn't have a way to ask which model was loaded. The second did.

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
<div class="throughput"><strong>Throughput</strong><div class="big-stat grape">0.22</div><b>requests per second</b><p>At both settings</p><div class="memory-reading"><span>Peak container memory</span><strong>1.27 of 2 GiB</strong><i></i></div></div>
</div>

<!--
4:23–5:07 · Compare the purple bars, then point to the throughput figure.

In November we tested how fast the service was on Virtech. What happens when two clients ask at once? The purple bars show our second run. With one request at a time, 95 percent of requests finished in about five seconds or less. With two at once, that cutoff rose to just over nine seconds. Either way, the machine finished roughly one forecast every four and a half seconds. The clients waited longer without getting any more work done.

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
5:07–5:45 · Follow both arrows into the release checks.

To run the same service on another machine, we need two things. The image contains the API and its libraries. The model sits in a separate folder that the container can read but can't change. In one test we edited a configuration file and left the weights alone. The weights still passed their check. But DVC gives us a fingerprint for the whole folder, and that check caught the change.

[Deployment check](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/43ffa8be5495c43eba611893214daa64059deacd/docs/virtech-deployment.md) · [Changed-configuration test](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/117) · [Virtech](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/d9fa80c26a607953c7762bec6b61f136767d83ef/docs/evidence/virtech-release-2026-12-12.md#from-validation-to-startup). Release preparation verifies the whole DVC directory. The model loader separately checks the SHA-256 of the weights.
-->

---
title: From checks to publication
tone: ink checks-slide
milestone: delivery
---

<h1>From checks to publication</h1>
<p class="intro tech-intro"><MediaIcon name="githubactions"/><span>The CI run on 13 December tested code added after publication.</span></p>
<div class="workflows">
  <section>
    <h2>CI on main</h2>
    <p>PR #118 · e14004e · 13 December</p>
    <dl><div><dt>Tests passed</dt><dd>1,180</dd></div><div><dt>Tests skipped</dt><dd>110</dd></div></dl>
  </section>
  <section>
    <h2>Release validation</h2>
    <p>Selected model · 43ffa8b · 12 December</p>
    <dl><div><dt>Data checks</dt><dd>118 passed</dd></div><div><dt>Model cases</dt><dd>23 passed</dd></div></dl>
  </section>
</div>
<div class="release-plan">
  <h2>RC1 and RC2 came from 43ffa8b</h2>
  <div><span>Checks saved in Actions</span><b>→</b><span>Private GitHub registry</span><b>→</b><span>Pulled on Virtech</span></div>
</div>

<!--
5:45–6:24 · Start with the model checks on the right, then compare the two dates.

On the right is the version we published. We checked the data and ran 23 cases with the trained model. In one, we raised recent demand and checked that the average forecast went up. The next day, over eleven hundred tests passed on newer code. Our two images, RC1 and RC2, still used the earlier version. We switched between them to see what would happen if an update failed.

[Integrated CI](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49120540659) · [Release validation](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49009274205) · [Both builds](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/d9fa80c26a607953c7762bec6b61f136767d83ef/docs/evidence/virtech-release-2026-12-12.md). CI on e14004e recorded 83% coverage. Release validation on 43ffa8b ran ten basic cases, twelve directional pairs and one control. CI on the release commit had 1,153 passes and 110 skips. Actions retains the archives for 90 days.
-->

---
title: If the new version fails
tone: ink rollback-slide
milestone: delivery
---

<h1>If the new version fails</h1>
<p class="intro">Both versions share one port. A switch briefly interrupts service.</p>
<div class="rollout">
<div class="roll-step"><span class="step-symbol">■</span><h2>Stop the old API</h2><p>Keep the image and weights.</p></div>
<b class="roll-arrow">→</b>
<div class="roll-step"><span class="step-symbol new">▶</span><h2>Start the new API</h2><p>Test a forecast.</p></div>
<div class="fork"><span></span></div>
<div class="outcomes"><div><b class="good">Forecast succeeds</b><span>Keep the new version.</span></div><div><b class="warn">Forecast fails</b><span>Restore the old version.<br/>Check a forecast again.</span></div></div>
</div>

<!--
6:24–6:51 · Follow the lower branch after the incoming API starts.

On Virtech both versions use the same port. We have to stop one before we can start the other. Imagine the incoming version says it's ready, then crashes before its first forecast. We deliberately stopped it at that point. How long would it take to get a working forecast back?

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
6:51–7:29 · Trace the lower bar from the failed check to the end of recovery.

On the top bar, switching to the second image took about 35 seconds, including the checks. On the way back we stopped the incoming API on purpose. That's the orange part. The check failed 34 seconds in. The controller automatically brought back the working version. All the checks passed 31 seconds later, about 65 seconds from the start. We sent the same input again and all 48 medians matched.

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
7:29–7:58 · Follow the dip in CPU use and compare it with memory below.

How would we spot a failure if we weren't watching? Here's a healthy run on a local machine with two CPU cores. We sent 36 requests in two bursts. In between, CPU use fell almost to zero. Memory barely changed because the model stayed loaded. Low CPU alone could just mean nobody's asking for a forecast.

[Service queries](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/monitoring/service/grafana/dashboards/service.json). The 11 December run completed 36 valid requests. Five-second Prometheus samples and a 20-second CPU rate produced these Grafana panels. Peak process RSS and peak Virtech container memory measure different things.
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
7:58–8:41 · Read the local timeline first. The 110 seconds belong to a separate test.

That's why Prometheus checks whether the API answers. In our local test, we stopped the service. The top row turns red, but the alert waits a minute. It fired after 64 seconds. After restarting, we got a forecast back in 15 seconds. On Virtech we checked whether the message got through. A test receiver got the alert after 110 seconds and later got the all-clear. But how would we know if the forecast itself was any good?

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
8:41–9:10 · Seven hours to the peak, two more for the reading to arrive.

Back to Tasmania. The top of the band at step fourteen was 565.5. Seven hours after the forecast, demand peaked at 570. We replayed the historical data as if readings were coming in live, with a two-hour delay. So we only found out at hour nine that the model had underestimated the peak.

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
9:10–9:47 · Advance once for step 26 and again for slide 18.

The orange dot is that peak. Look at the teal line leading up to it. For the first fifteen half-hours, every reading came in above the band. At step 26 it's the other way around. Demand fell to 426, about ten below the lower edge. Only 24 of the day's 48 readings were inside. Was this an unusual day?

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
9:47–10:21 · Compare 240 matches on the left with one dot on the right.

On Virtech we replayed one forecast per state. Five states times 48 steps gave us 240 readings to match. At first we had half. Eventually we had all 240. But how often did we get step fourteen right in Tasmania? We still had just one example. We set the minimum at 30, so the dashboard left that score blank.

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
10:21–10:46 · Follow the two lines to day 29.

So we replayed 30 days. Each dot here is one day's peak in Tasmania. On day 29 the model predicted a high of about 536. Demand only reached 441. That's quite a miss. Would we have done better if we'd simply used yesterday's readings?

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
10:46–11:17 · Compare the two markers for New South Wales, then scan down the rows.

We repeated the comparison from the start, this time on 30 validation days. The diamonds show the error when we use yesterday's reading at the same time. The dots show the error for Chronos. We scaled both using each state's training data. In New South Wales, Chronos roughly halved the error. It came out ahead in every state. How did the band do?

[Scoring protocol](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/docs/forecast-quality.md) · [Per-state results](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/monitoring/quality/validation-subset.json). MASE divides mean absolute error by the in-sample mean absolute weekly difference. Both methods use identical observations. The comparator uses lag 48, the training scale lag 336.
-->

---
title: The 80% band covered 66.6%
tone: paper coverage-slide
milestone: monitoring
---

<h1>The 80% band covered 66.6%</h1>
<p class="intro">4,792 of 7,200 readings fell inside the interval across five states.</p>
<CoveragePlot/>

<!--
11:17–11:51 · Point to the 80% line. The final count covers readings above the band in all five states.

The band covered two thirds of our 7,200 readings. We expected about one miss in five. We got one in three. Think back to that peak in Tasmania. How often did demand go above the upper edge? We'd expect about 10 percent of readings to do that. Across the five states we counted 1,060. That's nearly 15 percent.

[Coverage and counts](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/1f10222105a88f40be98ffe0f0c097376fa86c66/monitoring/quality/validation-subset.json). The interval is inclusive. There were 1,348 readings below the band and 1,060 above it. This is a 30-day validation subset, with 1,440 matched steps per state. The 80% figure comes from the quantiles.
-->

---
title: Which drift alerts persisted?
tone: ink drift-slide
milestone: monitoring
---

<h1>Which drift alerts persisted?</h1>
<p class="intro">Alibi Detect · Six eight-week windows per state</p>
<DriftWindows/>

<!--
11:51–12:31 · Find Queensland in windows three and four on both sides.

We also checked whether demand patterns had changed since training. We compared eight weeks of readings at a time with the training data. On the right we adjusted for seasonal changes. We got eleven alerts instead of eight. Only six came up both times, including these two in Queensland. An alert alone doesn't explain why the model missed a peak. Before retraining, we'd check whether the forecasts got worse in those same places and weeks.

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
12:31–13:20 · Point to partial logging. Read across the latency row, then the two recovery times.

One requirement is only partly met. Our replay client saves its forecasts, but if you call the API directly, that request stays out of the log. Take response time. Both November runs came in under the proposed limit of 5.75 seconds with one client. We still need to repeat that test on the published image. Recovery took 65 seconds from the stop and 31 from the failure. We’ve proposed limits for both. For interval coverage, we want to check the full year before setting a target.

[Requirements](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/80ad4e6e75e7dcc82ba1d981340911c6ea1655eb/docs/requirements.md) · [Proposals](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/132) · [Recovery](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/d9fa80c26a607953c7762bec6b61f136767d83ef/docs/evidence/virtech-release-2026-12-12.md). FR-14 covers replay traffic only. NFR-7 uses two earlier warm runs. NFR-12 measures through verification. NFR-17 calls for checking coverage and width on all 365 validation days before setting a target. NFR-9 proposes loopback and SSH without an API token for the demo.
-->

---
title: Can we trust the forecast?
tone: ink closing
milestone: overview
---

<img class="closing-loop" src="./assets/media/glass-loop.webp" alt="" />
<h1>Can we trust<br/>the forecast?</h1>
<p class="closing-intro">Chronos beat the previous-day baseline in all five states. Its 80% band covered two thirds of the readings.</p>
<div class="close-test"><h2>Next checks</h2><p>Retest latency on RC2. Confirm that our team receives the outage and recovery alerts.</p></div>

<!--
13:20–13:50 · Come back to the opening question about the peak in Tasmania.

A teammate pulled RC2 independently. We still need to check that our channel gets both the alert and the all-clear. So, would we use Chronos for tomorrow? Yes, for our best estimate. But remember Tasmania. It got the timing right and still missed the peak. We'd check more days before relying on that upper limit.

[Independent pull](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/128#pullrequestreview-6314811460) · [Deployment record](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/28e10817abad3bc3ea2dce0da5558f3f72458976/docs/final-delivery.md) · [Team notifications](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/109). A second operator verified RC2 by digest. The earlier alert and resolution reached a test receiver. The 30-day validation comparison does not establish full-year interval coverage.
-->
