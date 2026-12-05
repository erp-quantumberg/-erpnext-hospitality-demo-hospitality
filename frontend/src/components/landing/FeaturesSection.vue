<script setup>
const features = [
  { icon: '\u{1F514}', number: '01', title: 'Front desk and booking', text: 'Reservations, calendars, tape chart, guest records and room availability in one front desk view.' },
  { icon: '\u{1F9FE}', number: '02', title: 'Folios and GST', text: 'Guest folios, payments and India GST billing for property stays, with tax-ready invoice lines.' },
  { icon: '\u{1F916}', number: '03', title: 'Agent-native tools', text: 'Agent actions and activity records keep property work accountable and easy to review.' },
  { icon: '\u{1F9F9}', number: '04', title: 'Housekeeping', text: 'Room status, housekeeping tasks and laundry orders for daily operations.' },
]
</script>

<template>
  <section id="features" class="section section-features bg-white py-14 sm:py-16 lg:py-[72px]" aria-labelledby="features-title">
    <div class="container mx-auto w-full max-w-[1280px] px-4 sm:px-6 lg:px-8">
      <div class="section-head section-head-center mx-auto mb-10 max-w-3xl text-center lg:mb-12">
        <p class="eyebrow m-0 text-[13px] font-bold uppercase tracking-[0.18em] text-q-purple">What's inside</p>
        <h2 id="features-title" class="m-0 mt-3 text-[28px] font-extrabold leading-[1.2] tracking-[-0.015em] text-q-deep sm:text-[32px]">Core <span class="gradient-text bg-q bg-clip-text text-transparent [-webkit-text-fill-color:transparent]">hospitality workflows</span></h2>
        <p class="section-sub m-0 mt-4 text-[17px] leading-[1.65] text-q-muted">Practical capabilities for the front desk, the folio and every team in between.</p>
      </div>
      <div class="feature-grid grid grid-cols-1 gap-5 sm:grid-cols-2 min-[1100px]:grid-cols-4">
        <article v-for="feature in features" :key="feature.number" class="feature-card h-full rounded-2xl bg-q p-0.5 shadow-[0_10px_28px_rgba(41,33,50,0.06)] transition-[transform,box-shadow] duration-200 hover:-translate-y-1 hover:shadow-[0_20px_40px_rgba(41,33,50,0.12)] motion-reduce:transition-none">
          <div class="feature-inner flex h-full flex-col rounded-[14px] bg-white p-6">
            <div class="feature-top flex items-start justify-between gap-3">
              <span class="feature-icon inline-flex h-12 w-12 items-center justify-center rounded-xl bg-q-purple/10 text-2xl" aria-hidden="true">{{ feature.icon }}</span>
              <span class="feature-number text-xs font-bold tracking-[0.3px] text-q-muted/70">{{ feature.number }}</span>
            </div>
            <h3 class="m-0 mt-5 text-[17px] font-bold text-q-deep">{{ feature.title }}</h3>
            <p class="m-0 mt-2 text-[15px] leading-[1.6] text-q-muted">{{ feature.text }}</p>
          </div>
        </article>
      </div>
    </div>
  </section>
</template>
