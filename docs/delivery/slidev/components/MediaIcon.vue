<script setup>
defineProps({ name:String })
const icons = import.meta.glob('../assets/media/*.svg', { eager:true, import:'default' })
</script>
<template><img class="tech-icon" :src="icons['../assets/media/'+name+'.svg']" alt="" /></template>
