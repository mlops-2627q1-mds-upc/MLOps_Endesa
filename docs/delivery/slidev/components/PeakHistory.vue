<script setup>
import days from '../data/tasmania-peaks.json'
const x = day => 65 + (day - 1) * 880 / 29
const y = value => 274 - (value - 400) * 231 / 300
const highlight = days.find(row => row.day === 29)
const points = field => days.map(row => [x(row.day), y(row[field])].join(',')).join(' ')
</script>
<template>
  <div class="peaks">
    <div class="peaks-key"><strong>Daily peak demand</strong><span><i class="observed-key"></i>Observed</span><span><i class="predicted-key"></i>Forecast</span></div>
    <svg viewBox="0 0 1110 360" role="img" aria-label="Thirty daily peaks in Tasmania. On day 29 the highest median forecast was 535 and the observed peak was 441, in source units.">
      <g v-for="tick in [400,500,600,700]" :key="tick">
        <line x1="65" x2="945" :y1="y(tick)" :y2="y(tick)" stroke="#c6cfe2" stroke-width="1.6"/>
        <text x="50" :y="y(tick)+7" text-anchor="end">{{tick}}</text>
      </g>
      <rect :x="x(29)-14" y="35" width="28" height="239" fill="#7954cf" opacity=".10"/>
      <polyline :points="points('medianPeak')" fill="none" stroke="#6b42c9" stroke-width="4" stroke-dasharray="9 6" stroke-linejoin="round"/>
      <polyline :points="points('observedPeak')" fill="none" stroke="#007884" stroke-width="4.5" stroke-linejoin="round"/>
      <g v-for="row in days" :key="row.day">
        <circle :cx="x(row.day)" :cy="y(row.observedPeak)" r="4" fill="#007884"/>
      </g>
      <text x="1002" y="106" class="peak-label">Day 29</text>
      <g v-for="(key,i) in ['medianPeak','observedPeak']" :key="key" :transform="'translate('+x(highlight.day)+','+y(highlight[key])+')'">
        <path :d="i ? 'M0,0 L40,26 L78,26' : 'M0,0 L40,-11 L78,-11'" :stroke="i ? '#007884' : '#6b42c9'" fill="none" stroke-width="2.7"/>
        <circle r="8" :fill="i ? '#007884' : '#6b42c9'" stroke="#fff" stroke-width="2"/>
        <text x="87" :y="i ? 34 : -3" class="peak-label" :class="i ? 'recorded' : 'forecast'">{{highlight[key].toFixed(1)}}</text>
      </g>
      <text v-for="day in [1,5,10,15,20,25,30]" :key="day" :x="x(day)" y="306" text-anchor="middle">{{day}}</text>
      <text x="505" y="346" text-anchor="middle">Validation day</text>
    </svg>
  </div>
</template>
