<script setup>
import sample from '../data/tasmania.json'
import run from '../data/chronos-monitoring.json'
import docs from '../assets/media/swagger.png?inline'

const peak = sample.steps[sample.peakStep - 1]
const first = sample.historyStart.map(value => value.toFixed(1)).join(', ')
const last = sample.history.at(-1).toFixed(1)
</script>

<template>
  <div class="api-exchange">
    <section class="swagger-example">
      <img :src="docs" alt="FastAPI Swagger UI showing health, readiness, model metadata and the forecast route" />
      <p><b>{{ sample.state }}</b> &nbsp; [{{ first }}, …, {{ last }}]</p>
    </section>
    <section class="api-output">
      <h2>Peak at step {{ sample.peakStep }}</h2>
      <div class="api-quantile"><b>p10</b><span>Lower</span><strong>{{ peak.low.toFixed(1) }}</strong></div>
      <div class="api-quantile"><b>p50</b><span>Median</span><strong>{{ peak.median.toFixed(1) }}</strong></div>
      <div class="api-quantile"><b>p90</b><span>Upper</span><strong>{{ peak.high.toFixed(1) }}</strong></div>
      <div class="api-model">Checkpoint <span>{{ run.selectedWeightsSha256.slice(0, 10) }}…</span></div>
    </section>
  </div>
</template>
