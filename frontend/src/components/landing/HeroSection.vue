<script setup>
import { computed } from 'vue'
import BotBubble from './BotBubble.vue'
import QButton from './QButton.vue'

const props = defineProps({
  boot: { type: Object, required: true },
})

const contactUrl = computed(() => props.boot.contact_url || 'https://www.quantumberg.com/Contact')
const bubbleSrc = computed(() => '/assets/demo_hospitality/images/request-demo-bubble-600.png?v=' + (props.boot.bubble_asset_version || '0'))
const gifSrc = computed(() => '/assets/demo_hospitality/images/qbot.gif?v=' + (props.boot.bot_asset_version || '0'))
const stillSrc = computed(() => '/assets/demo_hospitality/images/qbot-still.png?v=' + (props.boot.bot_still_asset_version || '0'))
const heroSrc = computed(() => '/assets/demo_hospitality/images/screens/' + props.boot.hero_file_name + '?v=' + (props.boot.hero_asset_version || '0'))

const checks = [
  'Reservations and billing',
  'Housekeeping and POS',
  'GST and revenue',
]
</script>

<template>
  <section id="home" class="hero relative overflow-hidden bg-[linear-gradient(180deg,#fdf9fe_0%,#faf6fb_52%,#ffffff_100%)] pt-3 pb-8 lg:pt-2 lg:pb-6">
    <div class="hero-blob hero-blob-a pointer-events-none absolute top-[-160px] right-[-120px] h-[380px] w-[380px] rounded-full bg-[rgba(200,73,154,0.16)] blur-[48px]" aria-hidden="true"></div>
    <div class="hero-blob hero-blob-b pointer-events-none absolute top-[180px] left-[-160px] h-[300px] w-[300px] rounded-full bg-[rgba(69,61,137,0.08)] blur-[48px]" aria-hidden="true"></div>
    <div class="container hero-inner relative mx-auto grid w-full max-w-[1280px] grid-cols-1 items-center gap-y-10 px-4 sm:px-6 lg:min-h-[calc(100vh-104px)] lg:grid-cols-[0.9fr_1.1fr] lg:gap-x-16 lg:px-8">
      <div class="hero-copy min-w-0">
        <p class="pill m-0 inline-flex items-center gap-2 rounded-full border border-q-border bg-white px-4 py-1.5 text-[13px] font-semibold leading-[1.55] text-q-purple shadow-[0_1px_2px_rgba(0,0,0,0.05)]">
          <span class="pill-dot h-2 w-2 flex-none rounded-full bg-q" aria-hidden="true"></span>Hospitality Management
        </p>
        <h1 id="main-heading" tabindex="-1" class="m-0 mt-6 max-w-[660px] text-[32px] font-extrabold leading-[1.1] tracking-[-0.02em] text-q-deep focus:rounded-lg focus:outline-[3px] focus:outline-q-magenta focus:outline-offset-[6px] sm:text-[40px] lg:mt-4 lg:text-[44px]">
          Hospitality operations, brought into <span class="gradient-text bg-q bg-clip-text text-transparent [-webkit-text-fill-color:transparent]">one clear workspace</span>.
        </h1>
        <p class="hero-text m-0 mt-6 max-w-[600px] text-base leading-[1.65] text-q-muted sm:text-[17px] lg:mt-4 lg:text-base lg:leading-7">Explore reservations, guest folios, GST billing, housekeeping and revenue in a live Quantumberg sample hotel.</p>
        <div class="hero-cta mt-8 flex flex-col items-center gap-2 lg:mt-5 xl:flex-row xl:items-center xl:gap-3" data-hero-cta>
          <BotBubble :contact-url="contactUrl" :bubble-src="bubbleSrc" :gif-src="gifSrc" :still-src="stillSrc" />
          <span class="hero-or text-[20px] font-bold leading-[30px] text-q-deep">Or</span>
          <QButton variant="hero" href="/demo-login" class="max-[419px]:w-full max-[419px]:max-w-[320px]">Open Demo App</QButton>
        </div>
        <ul class="hero-checks m-0 mt-8 flex list-none flex-wrap items-center gap-x-5 gap-y-2 p-0 lg:mt-5 lg:gap-x-3 lg:text-xs">
          <li v-for="check in checks" :key="check" class="inline-flex items-center gap-1.5 text-sm font-medium leading-[1.5] text-q-muted">
            <span class="check-dot inline-flex h-3.5 w-3.5 flex-none items-center justify-center rounded-full bg-q text-white" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="8" height="8" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"></path></svg>
            </span>{{ check }}
          </li>
        </ul>
      </div>
      <div class="hero-visual min-w-0">
        <div class="hero-frame rounded-[26px] bg-q p-1.5 shadow-[0_30px_70px_rgba(48,16,68,0.18)]">
          <div class="browser-bar flex h-[34px] items-center gap-1.5 rounded-t-[20px] border-b border-q-border bg-white px-3.5" aria-hidden="true">
            <span class="browser-dot h-2 w-2 flex-none rounded-full bg-[#d9d1e2]"></span><span class="browser-dot h-2 w-2 flex-none rounded-full bg-[#d9d1e2]"></span><span class="browser-dot h-2 w-2 flex-none rounded-full bg-[#d9d1e2]"></span>
            <span class="browser-address ml-2 h-3 max-w-[220px] flex-1 rounded-full border border-q-border bg-q-bg"></span>
          </div>
          <div class="hero-mat rounded-b-[20px] bg-white p-2">
            <img
              v-if="boot.hero_file_exists"
              class="hero-screenshot block h-auto w-full rounded-xl border border-q-border object-contain object-top"
              :src="heroSrc"
              :width="boot.hero_width"
              :height="boot.hero_height"
              alt="Quantumberg hospitality dashboard showing rooms, reservations and revenue"
              loading="eager"
              fetchpriority="high"
            />
          </div>
        </div>
      </div>
    </div>
  </section>
</template>
