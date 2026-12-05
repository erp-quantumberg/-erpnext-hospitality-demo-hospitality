<script setup>
import LogoCard from './LogoCard.vue'
import { useScrollToTop } from '../../lib/scroll'

const { goToTop } = useScrollToTop()
</script>

<template>
  <footer class="site-footer bg-q-deep text-white">
    <div class="container footer-inner mx-auto w-full max-w-[1280px] px-4 pt-14 pb-10 sm:px-6 lg:px-8 max-[767px]:pt-12 max-[767px]:pb-8">
      <div class="footer-grid grid grid-cols-1 gap-8 lg:grid-cols-[1.4fr_1fr_1fr] lg:gap-10">
        <div class="footer-brand">
          <a class="footer-logo-card inline-flex items-center rounded-xl bg-white px-3.5 py-2" href="/" aria-label="Quantumberg Hospitality, back to top" @click="goToTop"><LogoCard /></a>
          <span class="footer-label mt-4 block text-[11px] font-bold uppercase tracking-[0.14em] text-white/70">HOSPITALITY PORTAL</span>
          <p class="m-0 mt-3 max-w-[420px] text-[15px] leading-[1.65] text-white/70">A Quantumberg hospitality workspace for reservations, folios, GST billing, housekeeping and revenue.</p>
        </div>
        <nav aria-label="Platform">
          <h2 class="footer-heading m-0 text-[13px] font-bold uppercase tracking-[0.16em] text-white/50">Platform</h2>
          <ul class="m-0 mt-4 flex list-none flex-col gap-2.5 p-0">
            <li><a class="inline-flex min-h-10 items-center text-[15px] text-white/75 no-underline hover:text-white" href="#home" @click="goToTop">Home</a></li>
            <li><a class="inline-flex min-h-10 items-center text-[15px] text-white/75 no-underline hover:text-white" href="#features">Features</a></li>
            <li><a class="inline-flex min-h-10 items-center text-[15px] text-white/75 no-underline hover:text-white" href="#explore">Explore</a></li>
          </ul>
        </nav>
        <nav aria-label="Resources">
          <h2 class="footer-heading m-0 text-[13px] font-bold uppercase tracking-[0.16em] text-white/50">Resources</h2>
          <ul class="m-0 mt-4 flex list-none flex-col gap-2.5 p-0">
            <li><a class="inline-flex min-h-10 items-center text-[15px] text-white/75 no-underline hover:text-white" href="/demo-login">Open Demo App</a></li>
            <li><a class="inline-flex min-h-10 items-center text-[15px] text-white/75 no-underline hover:text-white" href="/demo-login">Sign in</a></li>
          </ul>
        </nav>
      </div>
      <div class="footer-attribution mt-10 flex flex-col gap-2 border-t border-white/[0.12] pt-6">
        <p class="m-0 text-[13px] leading-[1.6] text-white/60">Quantumberg PMS is based on Kamra PMS. <a class="text-white/80" href="https://github.com/Kamra-PMS/kamra-pms" target="_blank" rel="noopener noreferrer">Kamra project</a>.</p>
        <p class="m-0 text-[13px] leading-[1.6] text-white/60">Kamra project licence: Apache License 2.0. Demo Hospitality app: MIT Licence.</p>
      </div>
      <div class="footer-bottom mt-4 border-t border-white/[0.12] pt-4"><p class="m-0 text-[13px] text-white/55">&copy; 2026 Quantumberg Tech Pvt Ltd &middot; Demo Hospitality Portal. All rights reserved.</p></div>
    </div>
  </footer>
</template>
