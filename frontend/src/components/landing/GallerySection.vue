<script setup>
defineProps({
  tiles: { type: Array, default: () => [] },
})

function tileHref(tile) {
  if (tile.guest_route) return tile.guest_route
  return '/demo-login?redirect-to=' + tile.staff_route
}

function tileSrc(tile) {
  return '/assets/demo_hospitality/images/screens/' + tile.file_name + '?v=' + (tile.asset_version || '0')
}
</script>

<template>
  <section id="explore" class="section section-explore bg-q-bg py-14 sm:py-16 lg:py-[72px]" aria-labelledby="explore-title">
    <div class="container mx-auto w-full max-w-[1280px] px-4 sm:px-6 lg:px-8">
      <div class="section-head section-head-center mx-auto mb-10 max-w-3xl text-center lg:mb-12">
        <p class="eyebrow m-0 text-[13px] font-bold uppercase tracking-[0.18em] text-q-purple">See it in action</p>
        <h2 id="explore-title" class="m-0 mt-3 text-[28px] font-extrabold leading-[1.2] tracking-[-0.015em] text-q-deep sm:text-[32px]">Explore the <span class="gradient-text bg-q bg-clip-text text-transparent [-webkit-text-fill-color:transparent]">workspace</span></h2>
        <p class="section-sub m-0 mt-4 text-[17px] leading-[1.65] text-q-muted">Screens from the sample hotel, linking into the demo or the guest-facing booking journey.</p>
      </div>
      <div class="gallery-grid grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
        <a v-for="tile in tiles" :key="tile.name" :href="tileHref(tile)" class="gallery-card group flex flex-col overflow-hidden rounded-[18px] border border-q-border bg-white text-inherit no-underline shadow-[0_10px_26px_rgba(48,16,68,0.06)] transition-[transform,box-shadow] duration-200 hover:-translate-y-1 hover:shadow-[0_20px_40px_rgba(48,16,68,0.12)] motion-reduce:transition-none">
          <div class="gallery-media relative aspect-[16/10] overflow-hidden border-b border-q-border bg-white bg-q-soft">
            <img v-if="tile.file_exists" class="block h-full w-full object-cover object-top transition-transform duration-[250ms] group-hover:scale-[1.03] motion-reduce:transition-none" :src="tileSrc(tile)" :width="tile.width" :height="tile.height" :alt="tile.title + ' screenshot'" loading="lazy" />
            <span v-else class="gallery-placeholder absolute inset-0 flex items-center justify-center text-[13px] font-bold uppercase tracking-[0.06em] text-q-purple">Preview coming soon</span>
          </div>
          <div class="gallery-body px-5 pt-[18px] pb-5">
            <h3 class="m-0 text-[17px] font-bold text-q-deep">{{ tile.title }}</h3>
            <p class="m-0 mt-1.5 text-sm leading-[1.55] text-q-muted">{{ tile.description }}</p>
          </div>
        </a>
      </div>
    </div>
  </section>
</template>
