<script setup>
import drill from '../data/virtech.json'

const routes = [
  ['/health','GET /health'],
  ['/ready','GET /ready'],
  ['/metrics','GET /metrics'],
  ['/forecast','POST /forecast'],
  ['/metadata','GET /metadata'],
]
</script>
<template>
  <div class="vm-proof">
    <div class="proof-number">
      <div class="big-stat ice">{{ drill.matchingMedians }}<span> / 48</span></div>
      <strong>identical median forecasts</strong>
      <p>The new API reveals the model ID before the first forecast.</p>
    </div>
    <div class="probe-sheet">
      <div class="probe-header"><span>Request</span><span>Baseline</span><span>New API</span></div>
      <div v-for="[key, label] in routes" :key="key">
        <span>{{ label }}</span>
        <b :class="drill.http.baseline[key] === 200 ? 'good' : 'warn'">{{ drill.http.baseline[key] }}</b>
        <b class="good">{{ drill.http.candidate[key] }}</b>
      </div>
    </div>
  </div>
</template>
