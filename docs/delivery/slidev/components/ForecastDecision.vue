<script setup>
import rows from '../data/coverage.json'
import tasmania from '../data/tasmania.json'

const peak = tasmania.steps[tasmania.peakStep - 1]
const total = rows.reduce((n, r) => n + r.matched, 0)
const above = rows.reduce((n, r) => n + r.above, 0)
const count = n => n.toLocaleString('en-US')
</script>

<template>
  <div class="decision">
    <h2>For tomorrow’s demand</h2>
    <p>We’d use Chronos. It beat the daily<br/>baseline in all five states.</p>
    <h2>For capacity planning</h2>
    <p>We’d leave a margin. Tasmania hit {{ peak.actual.toFixed(1) }}.<br/>Our upper estimate was {{ peak.high.toFixed(1) }}.</p>
  </div>
  <div class="risk">
    <h2>Above the upper estimate</h2>
    <div class="risk-number">{{ (100 * above / total).toFixed(1) }}<span>%</span></div>
    <p>{{ count(above) }} of {{ count(total) }} half-hour readings</p>
    <div class="bar expected">
      <div><b>Expected</b><strong>10%</strong></div>
      <i :style="{ width: 100 * total * 0.1 / above + '%' }"></i>
    </div>
    <div class="bar observed">
      <div><b>30-day replay</b><strong>{{ (100 * above / total).toFixed(1) }}%</strong></div>
      <i></i>
    </div>
  </div>
</template>

<style scoped>
.decision {
  position: absolute; top: 303px; left: var(--edge); width: 558px; letter-spacing: -.03em;
}
.decision h2 { color: #97e9f2; font-size: 37px; }
.decision h2:nth-of-type(2) { color: #ffce9c; margin-top: 37px; }
.decision p { margin-top: 10px; font-size: 29px; line-height: 1.33; color: #f0f3ff; }
.risk {
  position: absolute; top: 145px; right: var(--edge); width: 535px; padding: 37px 38px 40px;
  border: 1.5px solid #d2d1ff80; border-radius: 40px; box-sizing: border-box;
  background: linear-gradient(128deg,#22224fef,#26205acd 62%,#211851dd);
  box-shadow: inset 0 1px 5px #e6efff44,0 30px 60px #08051f48; backdrop-filter: blur(18px);
}
.risk h2 { font-size: 34px; }
.risk-number { margin: 11px 0 6px; font: 600 119px/1 var(--display); letter-spacing: -.085em; color: #ffce9c; }
.risk-number span { font-size: 79px; }
.risk p { font-size: 26px; letter-spacing: -.04em; }
.bar { margin-top: 31px; letter-spacing: -.03em; }
.bar div { display: flex; justify-content: space-between; font-size: 25px; }
.bar i { display: block; height: 14px; border-radius: 8px; margin-top: 9px; background: #99cfff; }
.observed i { background: linear-gradient(90deg,#ffb389,#ffdaae); }
@media (prefers-reduced-transparency:reduce), (prefers-contrast:more) {
  .risk { background: #1d2149; }
}
</style>
