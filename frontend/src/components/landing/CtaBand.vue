<script setup>
import QButton from './QButton.vue'
</script>

<template>
  <section class="cta-band relative overflow-hidden bg-q py-14 lg:pt-16 lg:pb-[72px]" aria-labelledby="cta-title">
    <div class="cta-dots pointer-events-none absolute inset-0 opacity-[0.14] [background-image:radial-gradient(circle,rgba(255,255,255,0.55)_1px,transparent_1.5px)] [background-size:22px_22px]" aria-hidden="true"></div>
    <div class="container cta-inner relative mx-auto w-full max-w-[860px] px-4 text-center sm:px-6 lg:px-8">
      <h2 id="cta-title" class="m-0 text-[28px] font-extrabold leading-[1.2] tracking-[-0.015em] text-white sm:text-[32px]">Ready to explore the hospitality workspace?</h2>
      <p class="m-0 mx-auto mt-4 max-w-[640px] text-[17px] leading-[1.6] text-white/90">Open the sample hotel, pick a role and follow a booking from the front desk to the folio.</p>
      <div class="cta-actions mt-8 flex flex-col items-stretch gap-3 sm:flex-row sm:items-center sm:justify-center">
        <QButton variant="light" href="/demo-login">Open Demo App<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"></path></svg></QButton>
        <QButton variant="outlineLight" href="/demo-login">Sign in</QButton>
      </div>
    </div>
  </section>
</template>
