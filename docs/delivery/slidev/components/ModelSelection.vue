<script setup>
// Full test year, equal state weights. The later monitoring replay is a validation subset.
const models = [
  ['Same time yesterday', 0.9885],
  ['Same time last week', 0.9617],
  ['Original Chronos', 0.8175],
  ['Fine-tuned Chronos', 0.5571],
]
const milestones = [
  ['M1', 'Forecast tomorrow', 'Five states, 48 half-hours each'],
  ['M2', 'Track each run', 'DVC for data, MLflow for runs'],
  ['M3', 'Test the model', 'Check its response to demand shifts'],
  ['M4', 'Serve the forecast', 'FastAPI loads the selected model'],
]
</script>

<template>
  <div class="recap">
    <div class="stages">
      <div v-for="[code, title, detail] in milestones" :key="code" class="stage">
        <b>{{ code }}</b>
        <div><h2>{{ title }}</h2><p>{{ detail }}</p></div>
      </div>
    </div>
    <div class="comparison">
      <div class="chart-heading">
        <h2>Mean test error</h2>
        <span>MASE ↓</span>
      </div>
      <p>365 days per state · Lower is better</p>
      <div class="results">
        <div v-for="[name, value] in models" :key="name" class="result">
          <div class="model"><span>{{ name }}</span><strong>{{ value.toFixed(4) }}</strong></div>
          <div class="track"><div :style="{ width: value * 100 + '%' }"></div></div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.recap { position: absolute; inset: 150px var(--edge) 62px; display: grid; grid-template-columns: 1fr 566px; gap: 48px; }
.stages { display: grid; grid-template-rows: repeat(4, 1fr); position: relative; }
.stages::before { content: ''; position: absolute; left: 36px; top: 12.5%; bottom: 12.5%; width: 3px; background: linear-gradient(#73dfdb, #8eaaf8, #bf92ff); }
.stage { --hue: #8cecdf; display: flex; align-items: center; gap: 26px; position: relative; }
.stage:nth-child(2) { --hue: #8ad5ff; }
.stage:nth-child(3) { --hue: #bbbdff; }
.stage:nth-child(4) { --hue: #d7adff; }
.stage b { display: grid; place-items: center; width: 74px; height: 74px; border-radius: 50%; color: var(--hue); border: 2px solid currentColor; background: #1b2045; font: 645 28px var(--display); letter-spacing: -.05em; }
.stage h2 { font-size: 35px; }
.stage p, .comparison p { color: #e2e8ff; font-size: 24px; letter-spacing: -.03em; margin-top: 6px; }
.comparison { padding: 31px 36px 36px; border: 1.5px solid #acb7ff7d; border-radius: 32px; box-shadow: inset 1px 1px 1px #ffffff12, 0 16px 42px #05082733; background: linear-gradient(125deg,#4d56a24d,#24294ca8); }
.chart-heading, .model { display: flex; align-items: baseline; justify-content: space-between; }
.chart-heading h2 { font-size: 38px; }
.chart-heading span { font-weight: 580; font-size: 25px; color: #a4e8ff; }
.results { margin-top: 24px; display: grid; gap: 18px; }
.model { font-size: 26px; letter-spacing: -.035em; }
.model strong { font: 590 30px var(--display); letter-spacing: -.025em; font-variant-numeric: tabular-nums; }
.track { background: #121b39; margin-top: 8px; }
.track, .track div { height: 17px; border-radius: 12px; }
.track div { background: linear-gradient(90deg, #858be6, #a5baff); }
.result:last-child .track div { background: linear-gradient(90deg,#2cbaa5,#89f6dc); }
.result:last-child .model { color: #92f3dc; font-weight: 650; }
</style>
