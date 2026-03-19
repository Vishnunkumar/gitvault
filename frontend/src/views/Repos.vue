<template>
  <div class="fade-enter-active">
    <div class="topbar">
      <div class="badge">
        <img :src="store.user?.avatar_url" class="av" />
        <div>
          <div class="uname">{{ store.user?.name || store.user?.login }}</div>
          <div class="mono muted" style="font-size:.68rem">@{{ store.user?.login }}</div>
        </div>
      </div>
      <button class="btn btn-sm btn-ghost" @click="logout">Sign out</button>
    </div>

    <div class="wrap">
      <h2>Pick your Vault</h2>
      <p class="muted" style="font-size:.83rem;margin-bottom:1.4rem">Select a private repo to use as file storage.</p>

      <div v-if="loading" class="row gap"><div class="spin" /><span class="mono muted" style="font-size:.75rem">Loading…</span></div>

      <div v-else-if="!repos.length" class="empty">
        <div style="font-size:2rem">📭</div>
        <div style="font-weight:700;margin-top:.4rem">No private repos yet</div>
      </div>

      <div v-else class="list">
        <div v-for="r in repos" :key="r.id" class="item" @click="open(r)">
          <div>
            <div style="font-weight:700;font-size:.88rem">{{ r.name }}</div>
            <div class="mono muted" style="font-size:.67rem;margin-top:2px">{{ r.full_name }} · {{ fmt(r.updated_at) }}</div>
          </div>
          <div class="row gap-sm">
            <span class="tag tag-p">Private</span>
            <span v-if="r.description?.includes('GitVault')" class="tag tag-v">Vault</span>
          </div>
        </div>
      </div>

      <hr class="div" />

      <div class="card">
        <div style="font-weight:700;font-size:.9rem;margin-bottom:.85rem">✦ New Vault Repo</div>
        <div v-if="cerr" class="err">{{ cerr }}</div>
        <div class="row gap">
          <input v-model="newName" class="inp" placeholder="my-vault" @keydown.enter="create" />
          <button class="btn btn-sm btn-green" :disabled="creating || !newName.trim()" @click="create">
            {{ creating ? '…' : 'Create →' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useVaultStore } from '../stores/vault.js'
import { useGithub } from '../composables/useGithub.js'

const router  = useRouter()
const store   = useVaultStore()
const github  = useGithub()
const repos   = ref([])
const loading = ref(true)
const newName = ref('')
const creating = ref(false)
const cerr    = ref('')

onMounted(async () => {
  try { repos.value = await github.listRepos() }
  catch (e) { window.$toast(e.message, 'error') }
  finally { loading.value = false }
})

function open(r) { store.setRepo(r); router.push(`/vault/${r.owner.login}/${r.name}`) }

async function create() {
  if (!newName.value.trim()) return
  creating.value = true; cerr.value = ''
  try {
    const r = await github.createRepo(newName.value.trim())
    repos.value.unshift(r); newName.value = ''
    window.$toast(`"${r.name}" created!`)
    open(r)
  } catch (e) { cerr.value = e.message }
  finally { creating.value = false }
}

function logout() { store.logout(); router.push('/') }
const fmt = (d) => new Date(d).toLocaleDateString()
</script>

<style scoped>
.topbar { display:flex; align-items:center; justify-content:space-between; padding:.9rem 1.8rem; background:var(--surface); border-bottom:1px solid var(--border); flex-wrap:wrap; gap:.75rem; }
.badge  { display:flex; align-items:center; gap:9px; }
.av     { width:36px; height:36px; border-radius:50%; border:2px solid var(--border); }
.uname  { font-weight:700; font-size:.88rem; }
.wrap   { max-width:640px; margin:0 auto; padding:2rem; }
h2      { font-size:1.35rem; font-weight:800; letter-spacing:-.02em; margin-bottom:.25rem; }
.empty  { text-align:center; padding:2.5rem 1rem; }
.list   { display:flex; flex-direction:column; gap:.55rem; margin-bottom:1.4rem; }
.item   { display:flex; align-items:center; justify-content:space-between; background:var(--surface); border:1px solid var(--border); border-radius:var(--r); padding:.9rem 1.1rem; cursor:pointer; transition:all .15s; }
.item:hover { border-color:var(--accent); background:var(--s2); transform:translateX(3px); box-shadow:-3px 0 0 var(--accent); }
.div    { border:none; border-top:1px solid var(--border); margin:1.4rem 0; }
.card   { background:var(--surface); border:1px solid var(--border); border-radius:var(--r); padding:1.3rem; }
.row    { display:flex; align-items:center; }
.gap    { gap:.7rem; }
.gap-sm { gap:4px; }
.row .inp { flex:1; }
</style>
