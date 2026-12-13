<script setup>
import windows from '../data/drift-windows.json'
import states from '../data/coverage.json'

const methods = [
  { title: 'Original', key: 'baseline_alerts' },
  { title: 'Seasonally adjusted', key: 'seasonal_adjusted_alerts' },
]
const alerts = method => windows.reduce((total, row) => total + row[method].length, 0)
const total = states.length * windows.length
const both = (w, state) => methods.every(m => w[m.key].includes(state))
const common = windows.reduce((n, w) => n + states.filter(s => both(w, s.state)).length, 0)
</script>

<template>
  <div class="alert-legend">
    <span><i></i>{{ common }} in both</span>
    <span><i class="original"></i>{{ alerts(methods[0].key) - common }} original only</span>
    <span><i class="adjusted"></i>{{ alerts(methods[1].key) - common }} adjusted only</span>
  </div>
  <div class="drift-matrices">
    <div v-for="method in methods" :key="method.key" class="drift-matrix">
      <div class="matrix-heading">
        <h2>{{ method.title }}</h2>
        <b>{{ alerts(method.key) }}<span> / {{ total }}</span></b>
      </div>
      <table :aria-label="method.title + ' drift flags by state and eight-week window'">
        <thead><tr><th scope="col">Window</th><th v-for="w in windows" :key="w.window" scope="col">{{ w.window }}</th></tr></thead>
        <tbody>
          <tr v-for="{ state } in states" :key="state">
            <th scope="row">{{ state }}</th>
            <td v-for="w in windows" :key="w.window">
              <i v-if="w[method.key].includes(state)" class="flag"
                 :class="{ common: both(w, state) }" role="img"
                 :aria-label="both(w, state) ? 'Alert in both analyses' : 'Alert in this analysis only'"></i>
              <i v-else role="img" aria-label="Clear"></i>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
