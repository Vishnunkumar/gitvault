<template>
  <div class="bg" /><div class="orb1" /><div class="orb2" />
  <div class="z1">
    <RouterView v-slot="{ Component }">
      <Transition name="fade"><component :is="Component" /></Transition>
    </RouterView>
  </div>

  <Transition name="fade">
    <div v-if="toast.show" :class="['toast', toast.type]">
      {{ toast.type === 'success' ? '✓' : '✗' }} {{ toast.msg }}
    </div>
  </Transition>
</template>

<script setup>
import { reactive } from 'vue'
const toast = reactive({ show: false, msg: '', type: 'success' })
let t = null
window.$toast = (msg, type = 'success') => {
  Object.assign(toast, { show: true, msg, type })
  clearTimeout(t); t = setTimeout(() => { toast.show = false }, 3200)
}
</script>

<style>
.toast {
  position: fixed; bottom: 1.4rem; right: 1.4rem; z-index: 9999;
  background: var(--s2); border: 1px solid var(--border); border-radius: 11px;
  padding: .75rem 1rem; font-size: .74rem; font-family: 'JetBrains Mono', monospace;
  box-shadow: 0 10px 36px rgba(0,0,0,.5); max-width: 280px;
}
.toast.success { border-color: rgba(61,255,192,.3); color: var(--green); }
.toast.error   { border-color: rgba(255,79,106,.3); color: var(--red);   }
.fade-enter-active, .fade-leave-active { transition: all .22s ease; }
.fade-enter-from, .fade-leave-to       { opacity: 0; transform: translateY(6px); }
</style>
