<script setup>
import { computed } from 'vue'

const props = defineProps({
  href: { type: String, required: true },
  target: { type: String, default: undefined },
  rel: { type: String, default: undefined },
  variant: { type: String, default: 'primary' },
})

const variants = {
  primary: 'button-primary min-h-10 border-0 bg-q px-5 py-2.5 text-[15px] font-semibold text-white shadow-[0_14px_34px_rgba(69,61,137,0.28)] hover:-translate-y-0.5 motion-reduce:transition-none',
  primaryLg: 'button-primary min-h-[44px] border-0 bg-q px-5 py-2.5 text-[15px] font-semibold text-white shadow-[0_14px_34px_rgba(69,61,137,0.28)] hover:-translate-y-0.5 motion-reduce:transition-none',
  hero: 'button-primary min-h-[44px] shrink-0 rounded-xl border-0 bg-q px-5 py-2.5 text-sm font-semibold text-white shadow-[0_8px_18px_rgba(69,61,137,0.2)] hover:-translate-y-0.5 motion-reduce:transition-none',
  secondary: 'button-secondary min-h-[44px] border-2 border-q-border bg-white px-6 py-3 text-base font-semibold text-q-ink hover:border-q-purple hover:text-q-purple motion-reduce:transition-none',
  light: 'button-light min-h-[44px] border-2 border-transparent bg-white px-6 py-3 text-base font-semibold text-q-purple shadow-[0_24px_60px_rgba(48,16,68,0.18)] hover:-translate-y-0.5 motion-reduce:transition-none',
  outlineLight: 'button-outline-light min-h-[44px] border-2 border-white/70 bg-transparent px-6 py-3 text-base font-semibold text-white hover:bg-white/10 motion-reduce:transition-none',
}

const variantClass = computed(() => variants[props.variant] || variants.primary)
</script>

<template>
  <a
    :href="href"
    :target="target"
    :rel="rel"
    :class="['button inline-flex cursor-pointer items-center justify-center gap-2 text-center font-sans leading-[1.2] no-underline transition-[transform,box-shadow,background-color,color] duration-[180ms] ease-[ease] motion-reduce:transition-none', variantClass]"
  >
    <slot />
  </a>
</template>
