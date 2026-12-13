<script setup>
import drill from '../data/virtech.json'
const { clean, failure, recovery, total } = drill.published.seconds
const x = s => 218 + s * 10.88
const time = s => (Math.round(10*s)/10).toFixed(1) + ' s'
</script>
<template>
  <div class="switch-chart">
    <svg viewBox="0 0 1152 414" role="img"
      :aria-label="`Virtech upgrade in ${time(clean)}. During the failure drill the check failed at ${time(failure)}. The controller restored RC2 and completed verification ${time(recovery)} later, ${time(total)} in total.`">
      <defs>
        <linearGradient id="upgrade" x1="0" x2="1" y1="0" y2="0"><stop stop-color="#4535ac"/><stop offset="1" stop-color="#7754df"/></linearGradient>
        <linearGradient id="restore" x1="0" x2="1" y1="0" y2="0"><stop stop-color="#056978"/><stop offset="1" stop-color="#027f93"/></linearGradient>
        <clipPath id="fault-bar"><rect :x="x(0)" y="218" :width="x(total)-x(0)" height="75" rx="14"/></clipPath>
      </defs>
      <g v-for="tick in [0,15,30,45,60,75]" :key="tick">
        <line :x1="x(tick)" :x2="x(tick)" y1="39" y2="319" stroke="#bcc8e2" stroke-width="1.5" />
        <text :x="x(tick)" y="351" text-anchor="middle">{{tick}} s</text>
      </g>
      <text x="0" y="106" class="row-title">Clean switch</text>
      <text x="0" y="264" class="row-title">Failure drill</text>
      <rect :x="x(0)" y="60" :width="x(clean)-x(0)" height="75" rx="14" fill="url(#upgrade)"/>
      <text :x="x(clean/2)" y="106" class="bar-label">RC2 verified</text>
      <text :x="x(clean)+20" y="110" class="switch-value clean">{{ time(clean) }}</text>
      <g clip-path="url(#fault-bar)">
        <rect :x="x(0)" y="218" :width="x(failure)-x(0)" height="75" fill="#ffd7b1"/>
        <rect :x="x(failure)" y="218" :width="x(total)-x(failure)" height="75" fill="url(#restore)"/>
      </g>
      <text :x="x(failure/2)" y="264" class="bar-label failed">RC1 attempt</text>
      <text :x="x((failure+total)/2)" y="264" class="bar-label">{{ time(recovery) }} to restore</text>
      <text :x="x(total)+19" y="268" class="switch-value restored">{{ time(total) }}</text>
      <line :x1="x(failure)" :x2="x(failure)" y1="199" y2="301" stroke="#a34618" stroke-width="3"/>
      <circle :cx="x(failure)" cy="218" r="7" stroke="#fff" stroke-width="2.5" fill="#b44618"/>
      <text :x="x(failure)" y="188" text-anchor="middle" class="failed">Check failed at {{ time(failure) }}</text>
      <text :x="x(37.5)" y="402" class="time-axis" text-anchor="middle">Time from stop request to completed checks</text>
    </svg>
  </div>
</template>
