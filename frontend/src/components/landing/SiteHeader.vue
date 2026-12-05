<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import LogoCard from './LogoCard.vue'
import { useScrollToTop } from '../../lib/scroll'

const { goToTop } = useScrollToTop()
const menuOpen = ref(false)
const buttonRef = ref(null)

function toggleMenu() { menuOpen.value = !menuOpen.value }
function closeMenu() { menuOpen.value = false }
function onHome(event) { closeMenu(); goToTop(event) }
function onKeydown(event) {
  if (event.key !== 'Escape' || !menuOpen.value) return
  closeMenu()
  if (buttonRef.value) buttonRef.value.focus()
}

onMounted(() => { document.addEventListener('keydown', onKeydown) })
onBeforeUnmount(() => { document.removeEventListener('keydown', onKeydown) })
</script>

<template>
  <header class="site-header sticky top-0 z-50 border-b border-q-border bg-white/[0.92] backdrop-blur-[12px]">
    <div class="container header-inner mx-auto flex min-h-16 w-full max-w-[1280px] items-center justify-between gap-3 px-4 sm:px-6 lg:min-h-[72px] lg:px-8">
      <a class="brand inline-flex min-h-12 items-center gap-3 no-underline" href="/" aria-label="Quantumberg Hospitality, back to top" @click="goToTop">
        <span class="brand-card inline-flex items-center rounded-xl bg-white p-1"><LogoCard /></span>
        <span class="brand-divider hidden h-7 w-px bg-q-border sm:inline-block" aria-hidden="true"></span>
        <span class="brand-label hidden text-[11px] font-bold uppercase tracking-[0.14em] text-q-muted sm:inline-block">HOSPITALITY PORTAL</span>
      </a>
      <nav class="desktop-nav hidden items-center gap-1 lg:flex" aria-label="Primary">
        <a class="inline-flex min-h-10 items-center rounded-lg px-3.5 py-2 text-[15px] font-medium text-q-muted no-underline hover:text-q-purple" href="#home" @click="onHome">Home</a>
        <a class="inline-flex min-h-10 items-center rounded-lg px-3.5 py-2 text-[15px] font-medium text-q-muted no-underline hover:text-q-purple" href="#features">Features</a>
        <a class="inline-flex min-h-10 items-center rounded-lg px-3.5 py-2 text-[15px] font-medium text-q-muted no-underline hover:text-q-purple" href="#explore">Explore</a>
        <a class="header-cta ml-2 inline-flex min-h-10 items-center justify-center gap-2 rounded-xl bg-q px-5 py-2.5 text-[15px] font-semibold leading-[1.2] text-white no-underline shadow-[0_14px_34px_rgba(69,61,137,0.28)] transition-transform duration-[180ms] ease-[ease] hover:-translate-y-0.5 motion-reduce:transition-none" href="/demo-login">Open Demo App</a>
      </nav>
      <button id="demo-menu-button" ref="buttonRef" class="menu-button inline-flex h-11 w-11 flex-none cursor-pointer items-center justify-center rounded-xl border border-q-border bg-white text-q-purple hover:bg-q-bg lg:hidden" type="button" :aria-expanded="menuOpen ? 'true' : 'false'" aria-controls="demo-mobile-menu" :aria-label="menuOpen ? 'Close menu' : 'Open menu'" @click="toggleMenu">
        <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"></path></svg>
      </button>
    </div>
    <div id="demo-mobile-menu" class="mobile-menu border-t border-q-border bg-white lg:hidden [&[hidden]]:hidden" :hidden="!menuOpen">
      <nav class="flex flex-col gap-1 px-4 pt-3 pb-5" aria-label="Mobile">
        <a class="flex min-h-11 items-center rounded-[10px] px-4 py-2.5 text-base font-medium text-q-ink no-underline hover:bg-q-bg hover:text-q-purple" href="#home" @click="onHome">Home</a>
        <a class="flex min-h-11 items-center rounded-[10px] px-4 py-2.5 text-base font-medium text-q-ink no-underline hover:bg-q-bg hover:text-q-purple" href="#features" @click="closeMenu">Features</a>
        <a class="flex min-h-11 items-center rounded-[10px] px-4 py-2.5 text-base font-medium text-q-ink no-underline hover:bg-q-bg hover:text-q-purple" href="#explore" @click="closeMenu">Explore</a>
        <a class="button button-primary mt-2 inline-flex min-h-11 items-center justify-center gap-2 rounded-xl bg-q px-5 py-2.5 text-[15px] font-semibold leading-[1.2] text-white no-underline shadow-[0_14px_34px_rgba(69,61,137,0.28)] transition-transform duration-[180ms] ease-[ease] hover:-translate-y-0.5 motion-reduce:transition-none" href="/demo-login" @click="closeMenu">Open Demo App</a>
      </nav>
    </div>
  </header>
</template>
