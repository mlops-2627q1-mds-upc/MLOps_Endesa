<script setup>
import { computed, ref, watch } from 'vue'
import { useSlideContext } from '@slidev/client'
import example from '../data/tasmania.json'

const props = defineProps({ observed: Boolean })
const left = 72
const right = 757
const top = 36
const bottom = 278
const horizon = example.steps.length
const offset = computed(() => props.observed ? 0 : example.history.length)
const x = i => left + i / (offset.value + horizon - 1) * (right - left)
const y = value => bottom - (value - 250) / 350 * (bottom - top)
const { $clicks, $renderContext } = useSlideContext()
const selected = ref(example.peakStep - 1)
const lowExample = 26
// Keep the slide remote and presenter view in step. The per-slide PDF keeps the last advance.
if (props.observed) {
  watch($clicks, clicks => {
    const live = ['slide', 'presenter'].includes($renderContext.value)
    selected.value = (live && clicks > 0 ? lowExample : example.peakStep) - 1
  }, { immediate: true })
}
const point = computed(() => example.steps[selected.value])
const countInside = example.steps.filter(row => row.low <= row.actual && row.actual <= row.high).length
const position = computed(() => {
  if (point.value.actual > point.value.high) return 'Above'
  if (point.value.actual < point.value.low) return 'Below'
  return 'Inside'
})

function line(points) {
  return points.map(([i, value], j) => (j ? 'L' : 'M') + x(i).toFixed(2) + ',' + y(value).toFixed(2)).join(' ')
}

const series = key => example.steps.map((step, i) => [i + offset.value, step[key]])
const band = computed(() => line([...series('high'), ...series('low').reverse()]) + ' Z')
const ticks = computed(() => props.observed
  ? [[0, '1'], [11, '12'], [23, '24'], [35, '36'], [47, '48']]
  : [[0, '−48 h'], [48, '−24 h'], [96, 'Start'], [143, '+24 h']])

function pick(event) {
  const box = event.currentTarget.getBoundingClientRect()
  const fraction = Math.max(0, Math.min(1, (event.clientX - box.left) / box.width))
  selected.value = Math.round(fraction * (horizon - 1))
}

function onKey(event) {
  if (event.key === 'Escape') {
    event.currentTarget.blur()
  } else if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
    const next = selected.value + (event.key === 'ArrowLeft' ? -1 : 1)
    selected.value = Math.max(0, Math.min(horizon - 1, next))
  } else if (event.key === 'Home') {
    selected.value = 0
  } else if (event.key === 'End') {
    selected.value = horizon - 1
  } else {
    return
  }
  event.stopPropagation()
  event.preventDefault()
}
</script>

<template>
  <div v-if="observed" class="reveal-count">
    <div class="big-stat aqua">{{ countInside }}<span> / {{ horizon }}</span></div>
    <strong>inside the band</strong>
    <div class="step-readout" aria-live="polite">
      <h2>Step {{ selected + 1 }}</h2>
      <div>Band <b>{{ point.low.toFixed(1) }}–{{ point.high.toFixed(1) }}</b></div>
      <div>Actual <b>{{ point.actual.toFixed(1) }}</b></div>
      <strong :class="{ outside: position !== 'Inside' }">{{ position }} the band</strong>
    </div>
  </div>
  <div class="plot-box">
    <div class="plot-label">Tasmania demand <span>· source units</span></div>
    <svg viewBox="0 0 792 330" :role="observed ? 'group' : 'img'"
      :aria-label="observed ? '48 Tasmania observations and their forecast intervals' : 'Two days of readings followed by a one-day Tasmania forecast'">
      <defs>
        <linearGradient :id="observed ? 'band-truth' : 'band-forecast'" x1="0" x2="0" y1="0" y2="1">
          <stop stop-color="#846bf8" stop-opacity=".46"/>
          <stop offset="1" stop-color="#9368f1" stop-opacity=".22"/>
        </linearGradient>
      </defs>
      <g v-for="tick in [300,400,500,600]" :key="tick">
        <line :x1="left" :x2="right" :y1="y(tick)" :y2="y(tick)" stroke="#d7ddf0" stroke-width="1.6"/>
        <text x="55" :y="y(tick)+7" text-anchor="end">{{tick}}</text>
      </g>
      <path :d="band" :fill="observed ? 'url(#band-truth)' : 'url(#band-forecast)'"/>
      <path v-for="key in ['high','low']" :key="key" :d="line(series(key))" fill="none" stroke="#9989dc" stroke-width="1.4"/>
      <path v-if="!observed" :d="line(example.history.map((v,i)=>[i,v]))" fill="none" stroke="#007b96" stroke-width="4.3" stroke-linecap="round" stroke-linejoin="round"/>
      <line v-if="!observed" :x1="x(95.5)" :x2="x(95.5)" :y1="top-4" :y2="bottom+2" stroke="#7477a5" stroke-width="2" stroke-dasharray="5 6"/>
      <path :d="line(series('median'))" fill="none" stroke="#6242cf" :stroke-width="observed ? 3 : 4.3" :stroke-dasharray="observed ? '6 5' : null" stroke-linejoin="round"/>
      <path v-if="observed" :d="line(series('actual'))" fill="none" stroke="#007b96" stroke-width="4.7" stroke-linejoin="round" stroke-linecap="round"/>
      <g v-if="observed">
        <line :x1="x(selected)" :x2="x(selected)" :y1="top" :y2="bottom" stroke="#202756" stroke-width="2" stroke-dasharray="4 5"/>
        <circle :cx="x(selected)" :cy="y(point.actual)" r="9" stroke="#fff" stroke-width="3" :fill="position === 'Inside' ? '#007b96' : '#bf4917'"/>
      </g>
      <circle v-else :cx="x(offset + example.peakStep - 1)" :cy="y(example.steps[example.peakStep - 1].median)" r="7" stroke="#fff" stroke-width="2.5" fill="#6242cf"/>
      <text v-for="[i,label] in ticks" :key="i" :x="x(i)" :y="bottom+30" text-anchor="middle">{{label}}</text>
      <rect v-if="observed" class="step-picker" tabindex="0" role="slider" aria-label="Inspect a half-hour forecast"
        aria-valuemin="1" :aria-valuemax="horizon" :aria-valuenow="selected+1"
        :aria-valuetext="'Step ' + (selected + 1) + ', ' + point.actual.toFixed(1) + ', ' + position.toLowerCase() + ' the band'"
        :x="left" :y="top" :width="right-left" :height="bottom-top" fill="transparent"
        @click.stop.prevent="pick" @keydown="onKey"/>
    </svg>
    <div v-if="observed" class="step-axis">Half-hour step</div>
    <div class="plot-key">
      <span><i class="swatch teal"></i>{{ observed ? 'Observed demand' : 'Past demand' }}</span>
      <span><i class="swatch violet" :class="{ dashed: observed }"></i>Median</span>
      <span><i class="swatch band"></i>80% band</span>
    </div>
  </div>
</template>
