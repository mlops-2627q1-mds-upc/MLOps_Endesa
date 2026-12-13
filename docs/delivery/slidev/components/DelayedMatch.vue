<script setup>
import sample from '../data/tasmania.json'
const step = sample.peakStep
const point = sample.steps[step - 1]
const halfHour = 30
const delayHours = sample.delay * halfHour / 60
const elapsedHours = step * halfHour / 60
</script>

<template>
  <div class="match">
    <div class="match-rail" aria-hidden="true">
      <div></div><div></div><div></div>
    </div>
    <div class="match-points">
      <section>
        <h2>Forecast sent</h2>
        <strong>{{ point.low.toFixed(1) }}–{{ point.high.toFixed(1) }}</strong>
        <p>80% band for step {{ step }}</p>
      </section>
      <section>
        <h2>After {{ elapsedHours }} hours</h2>
        <strong>{{ point.actual.toFixed(1) }}</strong>
        <p>Recorded demand</p>
      </section>
      <section>
        <h2>After {{ elapsedHours + delayHours }} hours</h2>
        <strong>Above the band</strong>
        <p>Reading available to score</p>
      </section>
    </div>
  </div>
</template>
