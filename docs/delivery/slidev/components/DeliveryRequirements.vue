<script setup>
import coverage from '../data/coverage.json'
import run from '../data/virtech.json'
import drift from '../data/drift-windows.json'

const count = coverage.reduce((s, row) => s + row.matched, 0)
const inside = coverage.reduce((s, row) => s + row.matched - row.below - row.above, 0)
const observed = (100 * inside / count).toFixed(1)
const alerts = drift.reduce((s, row) => s + row.baseline_alerts.length, 0)
const seconds = value => (Math.round(value * 10) / 10).toFixed(1) + ' s'
const drill = run.published.seconds
const tests = [
  ['FR-10–11', 'Forecasts', '512 readings in, 48 steps out'],
  ['FR-12–13', 'API checks', 'Input, model ID and health'],
  ['FR-14', 'Partial logging', 'Only replay requests are logged'],
  ['FR-15', 'Drift alerts', alerts + ' alerts before adjustment'],
]
// The right column is the proposal in #132, with no acceptance implied.
const measures = [
  ['Latency', 'NFR-7', ['4.79–5.03 s p95', 'One client in Nov.'], ['≤ 5.75 s', 'Retest on RC2']],
  ['Recovery', 'NFR-12', [seconds(drill.total) + ' from stop', seconds(drill.recovery) + ' from failure'], ['≤ 90 s', '≤ 45 s']],
  ['Coverage', 'NFR-17', [observed + '% in 30 days'], ['Review 365 days']],
  ['Access', 'NFR-9', ['SSH tunnel'], ['SSH, no API token']],
]
</script>

<template>
  <div class="requirement-pair">
    <section class="functional">
      <h2>Functional</h2>
      <div class="req-label">What we tested</div>
      <div v-for="[code, title, result] in tests" :key="code" class="req-test" :class="{ limited: code === 'FR-14' }">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <circle cx="12" cy="12" r="9.5"/>
          <path :d="code === 'FR-14' ? 'M12 7v6 M12 17v.1' : 'm7.5 12 3 3 6-6'"/>
        </svg>
        <div>
          <div class="req-name"><strong>{{ title }}</strong><b>{{ code }}</b></div>
          <p>{{ result }}</p>
        </div>
      </div>
    </section>
    <section class="quality">
      <h2>Non-functional</h2>
      <div class="measure req-label">
        <span>Requirement</span><span>Measured</span><span>Proposed</span>
      </div>
      <div v-for="[name, code, results, targets] in measures" :key="code" class="measure req-row">
        <div><strong>{{ name }}</strong><b>{{ code }}</b></div>
        <div><p v-for="line in results" :key="line">{{ line }}</p></div>
        <div><p v-for="line in targets" :key="line">{{ line }}</p></div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.requirement-pair { position: absolute; inset: 141px var(--edge) 49px; display: grid; grid-template-columns: 448px 1fr; gap: 25px; }
.requirement-pair section { --accent: #006773; display: grid; grid-template-rows: 64px 51px repeat(4, 1fr); padding: 28px 27px 14px; border: 1.5px solid white; border-radius: 30px; background: linear-gradient(132deg,rgba(255,255,255,.94),rgba(255,255,255,.69)); box-shadow: 0 14px 45px #263e7c12; }
.requirement-pair .quality { --accent: #562db1; }
.requirement-pair h2 { font-size: 41px; }
.req-label { display: flex; align-items: center; font-weight: 630; font-size: 23px; letter-spacing: -.035em; color: var(--accent); }
.req-test, .req-row { border-top: 1.25px solid #bec9e2; }
.req-test { display: grid; grid-template-columns: 31px 1fr; gap: 14px; align-items: center; }
.req-test svg { width: 31px; color: var(--accent); }
.req-test.limited { --accent: #9c4608; }
.limited strong { color: var(--accent); }
.req-name { display: flex; justify-content: space-between; align-items: baseline; }
.requirement-pair strong { font: 645 28px/1.2 var(--display); letter-spacing: -.04em; }
.requirement-pair b { display: block; font-size: 21px; font-weight: 610; color: var(--accent); letter-spacing: -.025em; }
.requirement-pair p { color: #233050; font: 460 23px/1.36 var(--type); letter-spacing: -.035em; }
.req-test p { margin-top: 5px; }
.measure { display: grid; grid-template-columns: 156px 232px 1fr; gap: 10px; align-items: center; }
.measure > :last-child { padding-left: 15px; }
.measure.req-label > :last-child { justify-self: start; color: #5627aa; background: #e9e2ff; padding: 3px 15px; border-radius: 20px; }
.measure.req-row > :last-child p { color: #4a2c90; font-weight: 570; }
</style>
