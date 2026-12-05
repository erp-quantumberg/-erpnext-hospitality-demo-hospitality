<script setup>
import { computed } from 'vue'
import CtaBand from '../components/landing/CtaBand.vue'
import FeaturesSection from '../components/landing/FeaturesSection.vue'
import GallerySection from '../components/landing/GallerySection.vue'
import HeroSection from '../components/landing/HeroSection.vue'
import SiteFooter from '../components/landing/SiteFooter.vue'
import SiteHeader from '../components/landing/SiteHeader.vue'
import { useBootData } from '../lib/boot'

const boot = useBootData()
const tiles = computed(() => (Array.isArray(boot.tiles) ? boot.tiles : []))
</script>

<template>
  <a
    class="skip-link absolute top-[-80px] left-4 z-[100] rounded-[10px] bg-white px-[18px] py-3 font-bold text-q-purple no-underline shadow-[0_12px_30px_rgba(48,16,68,0.2)] focus:top-3"
    href="#main-content"
  >Skip to content</a>
  <SiteHeader />
  <main id="main-content">
    <HeroSection :boot="boot" />
    <FeaturesSection />
    <GallerySection :tiles="tiles" />
    <CtaBand />
  </main>
  <SiteFooter />
</template>
