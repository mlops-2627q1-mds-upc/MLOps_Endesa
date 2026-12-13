<script setup>
const groups = [{name:'One at a time',x:150,values:[4.791,5.028]},{name:'Two at a time',x:445,values:[9.189,9.363]}]
const y = v => 337-v*25
</script>
<template>
<div class="latency-plot">
  <div class="plot-label">95th-percentile response time <span>· seconds</span></div>
  <svg viewBox="0 0 725 396" role="img" aria-label="Warm p95 latency in discovery and confirmation was 4.79 and 5.03 seconds at concurrency one, 9.19 and 9.36 seconds at concurrency two">
    <defs><linearGradient id="barA" x2="0" y2="1"><stop stop-color="#29b8dc"/><stop offset="1" stop-color="#087eb0"/></linearGradient><linearGradient id="barB" x2="0" y2="1"><stop stop-color="#9c7af4"/><stop offset="1" stop-color="#6346cb"/></linearGradient></defs>
    <g v-for="t in [0,2,4,6,8,10]" :key="t"><line x1="62" x2="701" :y1="y(t)" :y2="y(t)" stroke="#ced5e8" stroke-width="1.5"/><text x="45" :y="y(t)+7" text-anchor="end">{{t}}</text></g>
    <g v-for="g in groups" :key="g.name"><g v-for="(v,i) in g.values" :key="i"><rect :x="g.x+79*i" :y="y(v)" width="61" :height="337-y(v)" rx="9" :fill="i?'url(#barB)':'url(#barA)'"/><text class="value" :x="g.x+30+79*i" :y="y(v)-13" text-anchor="middle">{{v.toFixed(2)}}</text></g><text class="group" :x="g.x+70" y="376" text-anchor="middle">{{g.name}}</text></g>
  </svg>
  <div class="plot-key"><span><i class="swatch run1"></i>First run</span><span><i class="swatch run2"></i>Repeat run</span></div>
</div>
</template>
