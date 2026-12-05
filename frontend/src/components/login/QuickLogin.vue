<script setup>
import { ref } from 'vue'
import { useSignIn } from '../../lib/signin'

const props = defineProps({
  boot: { type: Object, required: true },
  redirectTarget: { type: String, required: true },
  accounts: { type: Array, default: () => [] },
})

const emit = defineEmits(['error'])

const { signInRole } = useSignIn(props.boot, props.redirectTarget)
const pendingRole = ref('')

async function login(account) {
  pendingRole.value = account.role_id
  emit('error', '')
  const ok = await signInRole(account.role_id)
  if (ok) {
    return
  }
  emit('error', 'Sign-in could not be completed.')
  pendingRole.value = ''
}
</script>

<template>
  <section
    class="demo-role-card w-full rounded-[20px] border border-q-border bg-white px-3.5 pt-3 pb-2.5 shadow-[0_14px_36px_rgba(69,61,137,0.11)]"
    aria-labelledby="demo-role-title"
  >
    <div
      class="demo-role-notice mb-2.5 rounded-[10px] border border-[#ead27a] bg-[#fff8db] text-center text-xs leading-[1.45] text-[#654d00]"
    >
      <p class="m-2">
        This is a shared demo with sample data. Do not enter real guest, payment or confidential
        information.
      </p>
    </div>
    <h2
      id="demo-role-title"
      class="m-0 text-center text-[11px] leading-[1.2] tracking-[0.08em] text-q-purple"
    >
      DEMO QUICK LOGIN
    </h2>
    <p class="demo-role-intro mt-[5px] mb-2 text-center text-[13px] text-q-muted">
      Select a role to sign in instantly
    </p>
    <div class="demo-role-grid grid grid-cols-2 gap-2 min-[380px]:grid-cols-3">
      <button
        v-for="account in accounts"
        :key="account.role_id"
        type="button"
        :data-role-id="account.role_id"
        :disabled="pendingRole === account.role_id"
        class="demo-role-button inline-flex h-11 cursor-pointer items-center justify-center gap-[7px] rounded-xl border border-q-border bg-white font-sans text-[13px] font-semibold text-q-ink hover:border-q-magenta hover:bg-q-purple-50 disabled:cursor-wait disabled:opacity-[0.65]"
        @click="login(account)"
      >
        <span class="demo-role-dot h-[7px] w-[7px] flex-none rounded-full bg-q" aria-hidden="true"></span>
        <span>{{ pendingRole === account.role_id ? 'Signing in...' : account.label }}</span>
      </button>
    </div>
  </section>
</template>
