<script setup>
import run from '../data/chronos-monitoring.json'
import drill from '../data/virtech.json'
import cpu from '../assets/media/chronos-cpu.png?inline'
import memory from '../assets/media/chronos-memory.png?inline'
import outage from '../assets/media/chronos-outage.png?inline'
defineProps({ availability: Boolean })
</script>
<template>
  <div v-if="availability" class="recovery-visual">
    <div class="recovery-measures">
      <div><b>{{ Math.round(run.stopToAlertSeconds) }} s</b><span>from stop to alert</span></div>
      <div><b>{{ Math.round(run.restartToForecastSeconds) }} s</b><span>from restart to forecast</span></div>
    </div>
    <img :src="outage" class="grafana-capture" alt="Grafana timeline. The API went down, the alert fired after a one-minute hold, and both recovered after restart."/>
    <div class="notice-path">
      <section>
        <h2>Virtech · Alert and resolution received</h2>
        <div class="notice-flow">
          <span><MediaIcon name="prometheus"/>Prometheus</span>
          <b>→</b><span>Alertmanager</span><b>→</b><span>Test webhook</span>
        </div>
      </section>
      <div class="notice-result">
        <b>{{ Math.round(drill.testWebhook.notifications[0].afterStopSeconds) }} s</b>
        <span>from stop to notification</span>
      </div>
    </div>
  </div>
  <div v-else class="resource-visual">
    <div class="resource-row">
      <div class="resource-measure"><span>Peak CPU</span><strong>{{ run.peakCores.toFixed(2) }}</strong><b>cores used</b></div>
      <img :src="cpu" class="grafana-capture" alt="Grafana CPU trace for two bursts of Chronos inference with a pause between them."/>
    </div>
    <div class="resource-row">
      <div class="resource-measure"><span>Peak memory</span><strong>{{ (run.peakRssBytes / 2**30).toFixed(2) }}</strong><b>GiB resident</b></div>
      <img :src="memory" class="grafana-capture" alt="Grafana process resident memory during the same two bursts of forecasts."/>
    </div>
  </div>
</template>
