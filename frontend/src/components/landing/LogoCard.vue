<script setup>
defineProps({
  src: { type: String, default: '/assets/demo_hospitality/images/quantumberg-logo.png?v=1307312' },
})
</script>

<template>
  <img :src="src" width="1307" height="312" alt="Quantumberg Technologies Private Limited" class="block h-8 w-auto" />
</template>
