<script setup>
import rows from '../data/coverage.json'
const names={NSW:'New South Wales',VIC:'Victoria',QLD:'Queensland',SA:'South Australia',TAS:'Tasmania'}
const x = c => 251+c*615
</script>
<template>
<div class="coverage-plot">
  <svg viewBox="0 0 984 350" role="img" aria-label="Observed coverage of an 80 percent forecast band, by Australian state. Every state falls below 80 percent.">
    <text :x="x(.8)" y="27" text-anchor="middle" class="target-text">80% expected</text>
    <line :x1="x(.8)" :x2="x(.8)" y1="41" y2="304" stroke="#603bc3" stroke-width="3" stroke-dasharray="5 6"/>
    <g v-for="(row,i) in rows" :key="row.state" :transform="'translate(0,'+(66+i*51)+')'">
      <text x="3" y="8" class="state">{{names[row.state]}}</text>
      <rect :x="x(0)" y="-5" width="615" height="10" rx="5" fill="#d9e0f1"/>
      <rect :x="x(0)" y="-6" :width="x(row.coverage)-x(0)" height="12" rx="6" :fill="row.state==='TAS'?'#7949d8':'#2586ad'"/>
      <circle :cx="x(row.coverage)" cy="0" r="9" :fill="row.state==='TAS'?'#7949d8':'#147a9f'" stroke="white" stroke-width="2"/>
      <text x="978" y="8" text-anchor="end" class="value">{{(row.coverage*100).toFixed(1)}}%</text>
    </g>
    <text v-for="v in [0,.25,.5,.75,1]" :x="x(v)" y="331" text-anchor="middle">{{v*100}}%</text>
  </svg>
</div>
</template>
