<script setup>
defineProps({
  contactUrl: { type: String, required: true },
  gifSrc: { type: String, required: true },
  stillSrc: { type: String, required: true },
  bubbleSrc: { type: String, required: true },
})
</script>

<template>
  <a
    class="hero-bot relative mx-auto block h-[245px] w-full max-w-[320px] shrink-0 rounded-xl focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-q-purple focus-visible:ring-offset-2 xl:mx-0"
    :href="contactUrl"
    target="_blank"
    rel="noopener noreferrer"
    aria-label="Request a demo from Quantumberg, opens quantumberg.com in a new tab"
    data-hero-bot
  >
    <picture class="hero-bot-picture absolute bottom-0 left-0 z-10 block w-[100px] leading-none">
      <source media="(prefers-reduced-motion: reduce)" :srcset="stillSrc" />
      <img
        class="hero-bot-gif block aspect-[400/432] h-auto w-full mix-blend-multiply"
        :src="gifSrc"
        width="400"
        height="432"
        alt=""
        aria-hidden="true"
        loading="eager"
        decoding="async"
        fetchpriority="low"
      />
    </picture>
    <span
      class="hero-bot-bubble absolute top-0 right-0 z-10 block aspect-[600/451] w-[230px] animate-hero-bot-float motion-reduce:animate-none"
      data-hero-bubble
    >
      <img
        class="hero-bot-bubble-img block aspect-[600/451] h-auto w-full"
        :src="bubbleSrc"
        width="600"
        height="451"
        alt=""
        aria-hidden="true"
        loading="eager"
        decoding="async"
      />
    </span>
  </a>
</template>
