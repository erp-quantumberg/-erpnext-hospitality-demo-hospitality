<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import LoginForm from '../components/login/LoginForm.vue'
import QuickLogin from '../components/login/QuickLogin.vue'
import { useBootData } from '../lib/boot'
import { resolveRedirectTarget } from '../lib/redirect'

const boot = useBootData()
const redirectTarget = resolveRedirectTarget(boot)
const error = ref('')
const logoSrc = '/assets/demo_hospitality/images/quantumberg-logo-520.png?v=520124'
const logoSet = logoSrc + ' 520w'
const accounts = computed(() => (Array.isArray(boot.demo_accounts) ? boot.demo_accounts : []))
const demoEnabled = computed(() => boot.demo_enabled !== false)

function onPageShow(event) {
  if (!event.persisted) {
    return
  }
  const input = document.getElementById('demo-login-password')
  if (input) {
    input.value = ''
  }
  fetch('/api/method/frappe.auth.get_logged_user', { credentials: 'same-origin' })
    .then((response) => response.json())
    .then((data) => {
      if (data && data.message && data.message !== 'Guest') {
        window.location.replace(redirectTarget)
      }
    })
    .catch(() => {})
}

onMounted(() => {
  window.addEventListener('pageshow', onPageShow)
})

onBeforeUnmount(() => {
  window.removeEventListener('pageshow', onPageShow)
})
</script>

<template>
  <a
    class="skip-link absolute -top-20 left-4 z-[100] rounded-[10px] bg-white px-[18px] py-3 font-bold text-q-purple no-underline shadow-[0_12px_30px_rgba(48,16,68,0.2)] focus:top-3"
    href="#demo-login-main"
    >Skip to sign in</a
  >
  <main
    id="demo-login-main"
    class="demo-login-page flex min-h-screen justify-center px-4 pt-6 pb-8 [background-image:radial-gradient(circle_at_15%_10%,rgba(200,73,154,0.1),transparent_28%),radial-gradient(circle_at_90%_90%,rgba(69,61,137,0.1),transparent_32%)] max-[360px]:px-3"
  >
    <section class="demo-login-column flex w-full max-w-[410px] flex-col gap-4" aria-labelledby="demo-login-title">
      <a
        class="demo-login-brand mx-auto flex h-[62px] w-[230px] items-center justify-center rounded-[14px] bg-white shadow-[0_8px_24px_rgba(69,61,137,0.1)]"
        href="/"
        aria-label="Quantumberg hospitality demo home"
      >
        <img
          :src="logoSrc"
          :srcset="logoSet"
          sizes="170px"
          width="520"
          height="124"
          alt="Quantumberg Technologies Private Limited"
          class="h-auto w-[170px] max-w-[calc(100%_-_40px)]"
        />
      </a>
      <LoginForm
        :boot="boot"
        :redirect-target="redirectTarget"
        :error="error"
        @error="error = $event"
      />
      <QuickLogin
        v-if="demoEnabled"
        :boot="boot"
        :redirect-target="redirectTarget"
        :accounts="accounts"
        @error="error = $event"
      />
    </section>
    <div id="demo-login-data" :data-redirect="redirectTarget" hidden></div>
  </main>
</template>
