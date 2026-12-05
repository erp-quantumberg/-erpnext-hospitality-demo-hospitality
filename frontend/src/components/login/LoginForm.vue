<script setup>
import { ref } from 'vue'
import { useSignIn } from '../../lib/signin'

const props = defineProps({
  boot: { type: Object, required: true },
  redirectTarget: { type: String, required: true },
  error: { type: String, default: '' },
})

const emit = defineEmits(['error'])
const { signInTyped } = useSignIn(props.boot, props.redirectTarget)
const email = ref('')
const password = ref('')
const showPassword = ref(false)
const submitting = ref(false)

function togglePassword() { showPassword.value = !showPassword.value }

async function onSubmit() {
  emit('error', '')
  submitting.value = true
  const ok = await signInTyped(email.value.trim(), password.value)
  if (ok) return
  password.value = ''
  emit('error', 'Sign-in could not be completed. Check your credentials.')
  submitting.value = false
}
</script>

<template>
  <section class="demo-login-card w-full rounded-[20px] border border-q-border bg-white p-5 shadow-[0_14px_36px_rgba(69,61,137,0.11)]" aria-labelledby="demo-login-title">
    <h1 id="demo-login-title" class="m-0 text-center text-[22px] font-bold leading-[1.2] text-q-deep max-[360px]:text-xl">Login to Quantumberg Hospitality</h1>
    <p class="demo-login-subtitle m-0 mt-1.5 mb-3.5 text-center text-[13px] leading-[1.45] text-q-muted">Welcome! Sign in to access the hospitality platform.</p>
    <div
      id="demo-login-error"
      class="demo-login-error text-center text-[13px] text-[#8a1f43]"
      :class="error ? 'mb-2.5 flex min-h-9 items-center justify-center rounded-[10px] border border-[#efb6c8] bg-[#fff5f8]' : 'm-0 min-h-0'"
      role="alert"
      aria-live="polite"
    >{{ error }}</div>
    <form id="demo-login-form" class="demo-login-form flex flex-col gap-3" method="post" action="/api/method/login" @submit.prevent="onSubmit">
      <div class="demo-field">
        <label for="demo-login-email" class="mb-1.5 block text-[13px] font-bold leading-none text-q-ink">Email or Username</label>
        <div class="demo-input-wrap relative flex items-center">
          <svg class="demo-input-icon absolute left-[13px] z-1 h-4 w-4 text-q-purple" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="8" r="3"></circle><path d="M5 20c.5-4 3-6 7-6s6.5 2 7 6"></path></svg>
          <input id="demo-login-email" v-model="email" name="usr" type="text" autocomplete="username" placeholder="Enter your email or username" required class="h-11 w-full rounded-xl border border-q-border bg-white py-0 pr-[70px] pl-10 font-sans text-sm leading-normal text-q-ink placeholder:text-[#8a8190] focus:border-q-magenta" />
        </div>
      </div>
      <div class="demo-field">
        <div class="demo-password-label flex items-center justify-between">
          <label for="demo-login-password" class="mb-1.5 block text-[13px] font-bold leading-none text-q-ink">Password</label>
          <a href="/login#forgot" class="mb-1.5 text-xs font-bold leading-[18px] text-q-purple no-underline">Forgot password?</a>
        </div>
        <div class="demo-input-wrap relative flex items-center">
          <svg class="demo-input-icon absolute left-[13px] z-1 h-4 w-4 text-q-purple" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="5" y="10" width="14" height="10" rx="2"></rect><path d="M8 10V7a4 4 0 0 1 8 0v3"></path></svg>
          <input id="demo-login-password" v-model="password" name="pwd" :type="showPassword ? 'text' : 'password'" autocomplete="current-password" placeholder="Enter your password" required class="h-11 w-full rounded-xl border border-q-border bg-white py-0 pr-[70px] pl-10 font-sans text-sm leading-normal text-q-ink placeholder:text-[#8a8190] focus:border-q-magenta" />
          <button id="demo-password-toggle" type="button" aria-controls="demo-login-password" :aria-pressed="showPassword ? 'true' : 'false'" class="absolute right-[9px] cursor-pointer border-0 bg-transparent font-sans text-xs font-bold text-q-purple" @click="togglePassword">{{ showPassword ? 'Hide' : 'Show' }}</button>
        </div>
      </div>
      <button id="demo-typed-submit" class="demo-login-submit h-11 w-full cursor-pointer rounded-xl border-0 bg-q font-sans text-sm font-bold leading-normal text-white shadow-[0_8px_18px_rgba(69,61,137,0.18)] hover:brightness-[0.96] disabled:cursor-wait disabled:opacity-[0.65]" type="submit" :disabled="submitting">{{ submitting ? 'Signing in...' : 'Sign in' }}</button>
    </form>
  </section>
</template>
