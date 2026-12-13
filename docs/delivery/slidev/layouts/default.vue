<script setup>
import { useSlideContext } from '@slidev/client'

const { $frontmatter } = useSlideContext()
const milestones = {
  overview: 'M4–M6',
  inception: 'M1 · Demand',
  recap: 'M1–M4',
  serving: 'M4 · Serving',
  delivery: 'M5 · Delivery',
  monitoring: 'M6 · Monitoring',
}
</script>

<template>
  <article class="slidev-layout canvas" :class="$frontmatter.tone || 'paper'">
    <span class="milestone" :class="$frontmatter.milestone">
      {{ milestones[$frontmatter.milestone] }}
    </span>
    <slot />
  </article>
</template>
