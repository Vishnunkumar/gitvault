<template>
  <div class="center fade-enter-active">
    <div class="card">
      <div class="logo">
        <div class="icon">🔐</div>
        <div>
          <div class="name">GitVault</div>
          <div class="sub mono muted">Private · AI-Searchable</div>
        </div>
      </div>

      <h1>Connect your GitHub</h1>
      <p class="muted desc">Use any private repo as free file storage. Images become searchable by text using CLIP.</p>

      <div v-if="err" class="err">{{ err }}</div>

      <label class="lbl">Personal Access Token</label>
      <input v-model="token" class="inp" type="password" placeholder="ghp_xxxxxxxxxxxx"
             autocomplete="off" @keydown.enter="login" style="margin-bottom:1.1rem" />
      <button class="btn btn-full" :disabled="loading || !token.trim()" @click="login">
        {{ loading ? 'Connecting…' : 'Connect to GitHub →' }}
      </button>

      <p class="hint mono muted">
        Need a token?
        <a href="https://github.com/settings/tokens/new?scopes=repo&description=GitVault" target="_blank">Create one here</a>
        — enable the <strong>repo</strong> scope.
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useVaultStore } from '../stores/vault.js'
import { useGithub } from '../composables/useGithub.js'

const router = useRouter()
const store  = useVaultStore()
const github = useGithub()
const token  = ref(store.token || '')
const loading = ref(false)
const err     = ref('')

async function login() {
  if (!token.value.trim()) return
  loading.value = true; err.value = ''
  store.setToken(token.value)
  try {
    store.setUser(await github.getUser())
    router.push('/repos')
  } catch (e) {
    err.value = e.message || 'Invalid token'
    store.setToken('')
  } finally { loading.value = false }
}
</script>

<style scoped>
.center { min-height:100vh; display:flex; align-items:center; justify-content:center; padding:2rem; }
.card   { background:var(--surface); border:1px solid var(--border); border-radius:20px; padding:2.8rem; width:100%; max-width:440px; box-shadow:0 0 80px rgba(91,91,255,.07); }
.logo   { display:flex; align-items:center; gap:12px; margin-bottom:2.2rem; }
.icon   { width:44px; height:44px; background:var(--accent); border-radius:12px; display:flex; align-items:center; justify-content:center; font-size:1.3rem; box-shadow:0 0 36px rgba(91,91,255,.35); animation:glow 3s ease-in-out infinite; }
@keyframes glow { 0%,100%{box-shadow:0 0 36px rgba(91,91,255,.35)} 50%{box-shadow:0 0 56px rgba(91,91,255,.6)} }
.name  { font-size:1.5rem; font-weight:800; letter-spacing:-.03em; }
.sub   { font-size:.63rem; margin-top:1px; }
h1     { font-size:1.6rem; font-weight:800; letter-spacing:-.03em; margin-bottom:.4rem; }
.desc  { font-size:.83rem; line-height:1.7; margin-bottom:1.8rem; }
.hint  { font-size:.68rem; margin-top:1.1rem; border-top:1px solid var(--border); padding-top:1rem; line-height:1.9; }
.hint a { color:var(--a2); text-decoration:none; }
.hint a:hover { text-decoration:underline; }
</style>
