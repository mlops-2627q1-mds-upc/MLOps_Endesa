<script setup>
import { replay } from '../data/virtech.json'
const stages = [
  { title: 'First check', count: replay.first, note: 'Still waiting for ' + (replay.steps-replay.first) + ' readings' },
  { title: 'After the delay', count: replay.last, note: 'Every forecast has a reading' },
]
const perGroup = replay.last / replay.insufficient
</script>
<template>
  <div class="replay-gate">
    <div class="join-checks">
      <div v-for="s of stages" :key="s.title" class="join-row">
        <div class="join-head"><h2>{{ s.title }}</h2><strong>{{ s.count }} / {{ replay.steps }}</strong></div>
        <div class="join-track" aria-hidden="true"><div :style="{width: s.count / replay.steps * 100 + '%'}"></div></div>
        <p>{{ s.note }}</p>
      </div>
    </div>
    <section class="horizon-check">
      <h2>Tasmania · Step 14</h2>
      <div class="big-stat grape">{{ perGroup }}<span> / {{ replay.minimum }}</span></div>
      <p>daily samples collected<br/><b>Score withheld</b></p>
      <div class="sample-dots" aria-hidden="true">
        <i v-for="i in replay.minimum" :key="i" :class="{ received: i <= perGroup }"></i>
      </div>
    </section>
  </div>
</template>
