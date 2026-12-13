<script setup>
import rows from '../data/coverage.json'
const names = { NSW:'New South Wales', VIC:'Victoria', QLD:'Queensland', SA:'South Australia', TAS:'Tasmania' }
const x = value => 245 + value * 420
</script>
<template>
  <div class="error-plot">
    <div class="error-key"><span><i></i>Chronos</span><span><i></i>Previous day</span></div>
    <svg viewBox="0 0 1100 366" role="img" aria-label="The model had lower mean absolute scaled error than the previous-day forecast in all five states, on the same first 30 validation origins per state.">
      <g v-for="v in [0,0.5,1,1.5]" :key="v">
        <line :x1="x(v)" :x2="x(v)" y1="5" y2="302" stroke="#d3d9e8" stroke-width="1.5"/>
        <text :x="x(v)" y="337" text-anchor="middle">{{v.toFixed(1)}}</text>
      </g>
      <g v-for="(row,i) in rows" :key="row.state" :transform="'translate(0,'+(33+i*58)+')'">
        <text class="state-name" x="2" y="8">{{names[row.state]}}</text>
        <line :x1="x(row.modelMASE)" :x2="x(row.lag48MASE)" y1="0" y2="0" stroke="#bcc6e0" stroke-width="5"/>
        <circle :cx="x(row.modelMASE)" cy="0" r="9" fill="#087e8c"/>
        <path :transform="'translate('+x(row.lag48MASE)+' 0)'" d="M0,-10 L10,0 0,10 -10,0Z" fill="#7543ca"/>
        <text class="error-label model" :x="x(row.modelMASE)-17" y="8" text-anchor="end">{{row.modelMASE.toFixed(2)}}</text>
        <text class="error-label prior" :x="x(row.lag48MASE)+17" y="8">{{row.lag48MASE.toFixed(2)}}</text>
      </g>
    </svg>
  </div>
</template>
