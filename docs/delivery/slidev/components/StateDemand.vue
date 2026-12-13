<script setup>
import geography from '../data/australia.json'
import series from '../data/state-week.json'
const states = [
  { code: 'NSW', color: '#3657bf', labelY: 155 },
  { code: 'VIC', color: '#bc4e18', labelY: 207 },
  { code: 'QLD', color: '#00766f', labelY: 239 },
  { code: 'SA', color: '#954189', labelY: 316 },
  { code: 'TAS', color: '#5832a6', labelY: 354 },
]
const colors = Object.fromEntries(states.map(s => [s.code, s.color]))
const x = i => 60 + i * 451 / 335
const y = value => 353 - value / 10000 * 320
const points = state => series[state].map((value, i) => [x(i), y(value)].join(',')).join(' ')
</script>

<template>
  <div class="state-figure">
    <svg class="states-map" viewBox="-4 -4 429 385" role="img" aria-label="Five series cover New South Wales, Victoria, Queensland, South Australia and Tasmania. Western Australia and the Northern Territory are outside the dataset.">
      <path v-for="area in geography" :key="area.state" :d="area.path"
        :fill="colors[area.state] || '#dce2f1'" stroke="#fff" stroke-width="1.7" stroke-linejoin="round"/>
      <g class="map-labels" fill="white" text-anchor="middle">
        <text x="298" y="141">QLD</text><text x="217" y="227">SA</text>
        <text x="306" y="242">NSW</text>
      </g>
      <path d="M302,285 L330,296 L351,296" class="map-leader"/>
      <text class="outer-label" x="357" y="304">VIC</text>
      <path d="M319,340 L343,354 L355,354" class="map-leader"/>
      <text class="outer-label" x="361" y="362">TAS</text>
    </svg>
    <div class="state-chart">
      <strong>Demand in source units</strong>
      <svg viewBox="0 0 612 402" role="img" aria-label="Demand during the same seven days in all five states. New South Wales has the highest readings and Tasmania the lowest in this window.">
        <g v-for="v in [0,2500,5000,7500,10000]" :key="v">
          <line x1="60" x2="511" :y1="y(v)" :y2="y(v)" stroke="#cdd4e8" stroke-width="1.5"/>
          <text x="50" :y="y(v)+7" text-anchor="end">{{ v === 0 ? 0 : v / 1000 + 'k' }}</text>
        </g>
        <g v-for="s in states" :key="s.code">
          <polyline :points="points(s.code)" fill="none" :stroke="s.color" stroke-width="3.3" stroke-linejoin="round"/>
          <path :d="'M511 '+y(series[s.code][335])+' L530 '+s.labelY+' H541'" fill="none" :stroke="s.color" stroke-width="2"/>
          <text x="548" :y="s.labelY+7" :style="{fill:s.color,fontWeight:700}">{{ s.code }}</text>
        </g>
        <text x="60" y="387" text-anchor="middle">Day 1</text>
        <text x="285" y="387" text-anchor="middle">Day 4</text>
        <text x="511" y="387" text-anchor="middle">Day 7</text>
      </svg>
    </div>
  </div>
</template>
