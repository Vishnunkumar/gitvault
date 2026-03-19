<template>
  <div class="vault fade-enter-active">

    <!-- Header -->
    <div class="hdr">
      <div class="hdr-l">
        <button class="btn btn-sm btn-ghost" style="min-width:34px;padding:0" @click="router.push('/repos')">←</button>
        <div>
          <div style="font-weight:800;font-size:.98rem">🔐 {{ repo }}</div>
          <div class="mono muted" style="font-size:.66rem">{{ owner }}/{{ repo }} · {{ files.length }} files · {{ idx.count }} indexed</div>
        </div>
      </div>
      <div class="hdr-r">
        <input ref="fi" type="file" multiple style="display:none" @change="onPick" />
        <button class="btn btn-sm" @click="fi.click()">↑ Upload</button>
        <button class="btn btn-sm btn-ghost" @click="load">↻</button>
        <button class="btn btn-sm btn-green" :disabled="indexing" @click="index(false)">
          {{ indexing ? 'Indexing…' : idx.count ? `✦ ${idx.count} indexed` : '✦ Index' }}
        </button>
      </div>
    </div>

    <div class="body">

      <!-- Search -->
      <div class="search-wrap">
        <div class="sbox" :class="{ active: q }">
          <span>🔍</span>
          <input v-model="q" class="sinp" placeholder="Search images by description… e.g. 'sunset on beach'" @input="debounce" @keydown.escape="q='';results=[]" />
          <button v-if="q" class="sclear" @click="q='';results=[]">✕</button>
        </div>
        <div v-if="!idx.count && !indexing" class="mono muted" style="font-size:.7rem;margin-top:.4rem">⚠ Index images first to enable search</div>
        <div v-if="searching" class="mono muted" style="font-size:.7rem;margin-top:.4rem">
          <span class="dot" /> Searching with CLIP…
        </div>
      </div>

      <!-- Drop zone -->
      <div class="dz" :class="{ over: drag }"
        @dragover.prevent="drag=true" @dragleave="drag=false"
        @drop.prevent="e=>{drag=false;onDrop(e)}" @click="fi.click()">
        <div style="font-size:1.8rem">{{ drag ? '📬' : '📂' }}</div>
        <div style="font-weight:700;font-size:.88rem">{{ drag ? 'Drop to upload' : 'Drag & drop or click to upload' }}</div>
        <div class="mono muted" style="font-size:.7rem">Images, PDFs, docs, anything</div>
      </div>

      <!-- Upload queue -->
      <div v-for="u in uploads.queue.value" :key="u.id" class="uitem">
        <div style="display:flex;justify-content:space-between;font-size:.72rem;margin-bottom:5px">
          <span class="mono">{{ u.name }}</span>
          <span class="mono muted">{{ u.pct }}%</span>
        </div>
        <div class="pbar"><div class="pfill" :style="{width:u.pct+'%'}" /></div>
      </div>

      <!-- Search results -->
      <template v-if="q && !searching">
        <div class="mono muted" style="font-size:.72rem;margin-bottom:.85rem">
          {{ results.length }} result{{ results.length !== 1 ? 's' : '' }} for <strong style="color:var(--a2)">"{{ q }}"</strong>
        </div>
        <div v-if="!results.length" class="empty">
          <div style="font-size:2rem">🔎</div>
          <div style="font-weight:700;margin-top:.4rem">No matches</div>
          <div class="mono muted" style="font-size:.75rem">Try a different description</div>
        </div>
        <div v-else class="sgrid">
          <div v-for="r in results" :key="r.name" class="sc" @click="preview=r">
            <div class="sc-img"><img :src="r.url" :alt="r.name" loading="lazy" /></div>
            <div class="sc-score">{{ (r.score*100).toFixed(0) }}%</div>
            <div class="sc-info">
              <div class="sc-name" :title="r.name">{{ r.name }}</div>
              <div class="pbar" style="margin-top:4px"><div class="pfill" :style="{width:(r.score*100)+'%',opacity:Math.max(.25,r.score)}" /></div>
            </div>
          </div>
        </div>
      </template>

      <!-- All files -->
      <template v-else-if="!q">
        <div v-if="loading" style="display:flex;align-items:center;gap:.7rem;padding:3rem 0">
          <div class="spin" /><span class="mono muted" style="font-size:.75rem">Loading…</span>
        </div>
        <div v-else-if="!files.length" class="empty">
          <div style="font-size:2.2rem">🗃️</div>
          <div style="font-weight:700;margin-top:.4rem">Vault is empty</div>
        </div>
        <template v-else>
          <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:.85rem">
            <span class="mono muted" style="font-size:.7rem">{{ files.length }} items</span>
            <div style="display:flex;gap:3px">
              <button :class="['vbtn', view==='grid'?'va':'']" @click="view='grid'">⊞</button>
              <button :class="['vbtn', view==='list'?'va':'']" @click="view='list'">☰</button>
            </div>
          </div>

          <div v-if="view==='grid'" class="grid">
            <div v-for="f in files" :key="f.sha" class="fc" @click="preview=f">
              <div class="fc-t">
                <img v-if="isImg(f.name)" :src="f.download_url" loading="lazy" />
                <span v-else class="fc-ico">{{ ico(f.name) }}</span>
              </div>
              <div class="fc-info">
                <div class="fc-n" :title="f.name">{{ f.name }}</div>
                <div class="mono muted" style="font-size:.6rem">{{ sz(f.size) }}</div>
              </div>
              <div class="fc-act" @click.stop>
                <button class="ab ad" @click="dl(f)">⬇</button>
                <button class="ab ar" @click="del(f)">✕</button>
              </div>
            </div>
          </div>

          <div v-else class="flist">
            <div v-for="f in files" :key="f.sha" class="fl" @click="preview=f">
              <span style="font-size:1.3rem;width:34px;text-align:center;flex-shrink:0">{{ ico(f.name) }}</span>
              <div style="flex:1;min-width:0">
                <div style="font-size:.84rem;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{{ f.name }}</div>
                <div class="mono muted" style="font-size:.66rem">{{ sz(f.size) }}</div>
              </div>
              <div style="display:flex;gap:5px" @click.stop>
                <button class="ab ad" @click="dl(f)">⬇</button>
                <button class="ab ar" @click="del(f)">✕</button>
              </div>
            </div>
          </div>
        </template>
      </template>
    </div>

    <!-- Preview modal -->
    <Teleport to="body">
      <Transition name="fade">
        <div v-if="preview" class="overlay" @click="preview=null">
          <div class="modal" @click.stop>
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:1rem">
              <div style="font-weight:700;font-size:.9rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:360px">{{ ico(preview.name) }} {{ preview.name }}</div>
              <button class="mcls" @click="preview=null">✕</button>
            </div>
            <img v-if="isImg(preview.name)" :src="preview.download_url||preview.url" class="mimg" />
            <div v-else class="mdoc">
              <div style="font-size:3rem">{{ ico(preview.name) }}</div>
              <div style="font-weight:700">{{ preview.name }}</div>
              <div class="mono muted" style="font-size:.7rem">{{ sz(preview.size) }}</div>
              <button class="btn btn-sm btn-green" @click="dl(preview);preview=null">⬇ Download</button>
            </div>
            <div v-if="preview.score!=null" class="mono muted" style="font-size:.7rem;text-align:center;margin-top:.75rem">
              CLIP similarity: <strong style="color:var(--a2)">{{ (preview.score*100).toFixed(1) }}%</strong>
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useVaultStore } from '../stores/vault.js'
import { useGithub } from '../composables/useGithub.js'
import { useUpload } from '../composables/useUpload.js'

const route  = useRoute()
const router = useRouter()
const store  = useVaultStore()
const github = useGithub()

const owner = computed(() => route.params.owner)
const repo  = computed(() => route.params.repo)
const full  = computed(() => `${owner.value}/${repo.value}`)

const files   = ref([])
const loading = ref(false)
const view    = ref('grid')
const drag    = ref(false)
const fi      = ref(null)
const preview = ref(null)
const idx     = ref({ count: 0, files: [] })
const indexing = ref(false)
const q        = ref('')
const results  = ref([])
const searching = ref(false)
let st = null

// Upload composable
const uploads = useUpload(full, async (file) => {
  window.$toast(`${file.name} uploaded!`)
  await load()
  if (isImg(file.name)) await index(false)
})

async function load() {
  loading.value = true
  try {
    const data = await github.listVault(full.value)
    files.value = Array.isArray(data) ? data : []
  } catch (_) { files.value = [] }
  finally { loading.value = false }
}

async function checkIdx() {
  try {
    const r = await fetch(`/api/index/status/${full.value}`)
    if (r.ok) { const d = await r.json(); idx.value = { count: d.indexed_count, files: d.files } }
  } catch (_) {}
}

async function index(force) {
  indexing.value = true
  try {
    const r = await fetch('/api/index', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ github_token: store.token, repo_full_name: full.value, force_reindex: force }),
    })
    const d = await r.json()
    idx.value.count = d.total
    window.$toast(`Indexed ${d.indexed} new image${d.indexed !== 1 ? 's' : ''} (${d.total} total)`)
  } catch (e) { window.$toast(e.message, 'error') }
  finally { indexing.value = false }
}

function debounce() {
  clearTimeout(st)
  if (!q.value.trim()) { results.value = []; return }
  st = setTimeout(search, 480)
}

async function search() {
  if (!q.value.trim()) return
  searching.value = true
  try {
    const r = await fetch('/api/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ github_token: store.token, repo_full_name: full.value, query: q.value, top_k: 20 }),
    })
    const d = await r.json()
    results.value = d.results
  } catch (e) { window.$toast(e.message, 'error') }
  finally { searching.value = false }
}

function onPick(e) { uploads.uploadMany(e.target.files); e.target.value = '' }
function onDrop(e) { uploads.uploadMany(e.dataTransfer.files) }

async function dl(f) {
  try {
    const data  = await github.getFile(full.value, f.name)
    const bytes = Uint8Array.from(atob(data.content.replace(/\n/g, '')), c => c.charCodeAt(0))
    const url   = URL.createObjectURL(new Blob([bytes]))
    Object.assign(document.createElement('a'), { href: url, download: f.name }).click()
    URL.revokeObjectURL(url)
  } catch (e) { window.$toast(e.message, 'error') }
}

async function del(f) {
  if (!confirm(`Delete "${f.name}"?`)) return
  try {
    await github.deleteFile(full.value, f.name, f.sha)
    files.value = files.value.filter(x => x.sha !== f.sha)
    window.$toast(`${f.name} deleted`)
  } catch (e) { window.$toast(e.message, 'error') }
}

const isImg = (n) => /\.(jpg|jpeg|png|gif|webp|svg|bmp)$/i.test(n)
const sz    = (b) => b < 1048576 ? (b/1024).toFixed(1)+' KB' : (b/1048576).toFixed(1)+' MB'
function ico(n) {
  const e = (n.split('.').pop()||'').toLowerCase()
  return ({jpg:'🖼️',jpeg:'🖼️',png:'🖼️',gif:'🖼️',webp:'🖼️',svg:'🖼️',pdf:'📄',doc:'📝',docx:'📝',xls:'📊',xlsx:'📊',csv:'📊',zip:'🗜️',mp4:'🎬',mp3:'🎵',txt:'📃',md:'📃',py:'🐍'})[e]||'📁'
}

const onKey = (e) => { if (e.key === 'Escape') preview.value = null }
onMounted(() => { window.addEventListener('keydown', onKey); load(); checkIdx() })
onUnmounted(() => window.removeEventListener('keydown', onKey))
</script>

<style scoped>
.vault { min-height:100vh; display:flex; flex-direction:column; }
.hdr   { display:flex; align-items:center; justify-content:space-between; padding:.85rem 1.4rem; background:var(--surface); border-bottom:1px solid var(--border); flex-wrap:wrap; gap:.7rem; position:sticky; top:0; z-index:10; backdrop-filter:blur(10px); }
.hdr-l { display:flex; align-items:center; gap:11px; }
.hdr-r { display:flex; gap:7px; flex-wrap:wrap; }
.body  { padding:1.4rem; flex:1; max-width:1080px; margin:0 auto; width:100%; }

/* search */
.search-wrap { margin-bottom:1.1rem; }
.sbox  { display:flex; align-items:center; gap:.65rem; background:var(--surface); border:1px solid var(--border); border-radius:12px; padding:.7rem 1rem; transition:all .2s; }
.sbox.active { border-color:var(--accent); box-shadow:0 0 0 3px rgba(91,91,255,.1); }
.sinp  { flex:1; background:transparent; border:none; outline:none; color:var(--text); font-family:'Syne',sans-serif; font-size:.88rem; }
.sinp::placeholder { color:var(--muted); }
.sclear { background:none; border:none; color:var(--muted); cursor:pointer; font-size:.82rem; padding:0 4px; }
.dot   { display:inline-block; width:6px; height:6px; background:var(--accent); border-radius:50%; animation:blink .8s ease-in-out infinite; vertical-align:middle; margin-right:4px; }
@keyframes blink { 0%,100%{opacity:1}50%{opacity:.2} }

/* drop zone */
.dz    { border:2px dashed var(--border); border-radius:16px; padding:1.8rem; text-align:center; cursor:pointer; transition:all .2s; margin-bottom:1.1rem; background:var(--surface); }
.dz:hover,.dz.over { border-color:var(--accent); background:rgba(91,91,255,.04); }

/* upload queue */
.uitem { background:var(--surface); border:1px solid var(--border); border-radius:9px; padding:.7rem .9rem; margin-bottom:.5rem; }

/* search grid */
.sgrid { display:grid; grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); gap:.85rem; }
.sc    { background:var(--surface); border:1px solid var(--border); border-radius:var(--r); overflow:hidden; cursor:pointer; transition:all .15s; position:relative; }
.sc:hover { border-color:var(--accent); transform:translateY(-2px); box-shadow:0 7px 22px rgba(91,91,255,.13); }
.sc-img { height:110px; overflow:hidden; background:var(--s2); }
.sc-img img { width:100%; height:100%; object-fit:cover; }
.sc-score { position:absolute; top:5px; right:5px; background:rgba(91,91,255,.85); color:#fff; font-size:.58rem; font-family:'JetBrains Mono',monospace; font-weight:600; padding:2px 5px; border-radius:4px; }
.sc-info { padding:.6rem; }
.sc-name { font-size:.72rem; font-weight:600; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; margin-bottom:3px; }

/* view toggle */
.vbtn { width:30px; height:30px; border-radius:7px; border:1px solid var(--border); background:transparent; color:var(--muted); cursor:pointer; display:flex; align-items:center; justify-content:center; font-size:.85rem; transition:all .14s; }
.va   { background:var(--accent); color:#fff; border-color:var(--accent); }
.vbtn:hover:not(.va) { background:var(--s2); color:var(--text); }

/* file grid */
.grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(148px,1fr)); gap:.85rem; }
.fc   { background:var(--surface); border:1px solid var(--border); border-radius:var(--r); overflow:hidden; cursor:pointer; transition:all .15s; position:relative; }
.fc:hover { border-color:var(--accent); transform:translateY(-2px); box-shadow:0 7px 22px rgba(91,91,255,.13); }
.fc-t    { height:105px; background:var(--s2); display:flex; align-items:center; justify-content:center; overflow:hidden; }
.fc-t img { width:100%; height:100%; object-fit:cover; }
.fc-ico  { font-size:2.2rem; }
.fc-info { padding:.6rem; }
.fc-n    { font-size:.72rem; font-weight:600; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; margin-bottom:2px; }
.fc-act  { position:absolute; top:5px; right:5px; display:flex; gap:3px; opacity:0; transition:opacity .14s; }
.fc:hover .fc-act { opacity:1; }

/* file list */
.flist { display:flex; flex-direction:column; gap:5px; }
.fl    { display:flex; align-items:center; gap:11px; background:var(--surface); border:1px solid var(--border); border-radius:9px; padding:.65rem .9rem; cursor:pointer; transition:all .14s; }
.fl:hover { border-color:var(--accent); background:var(--s2); }

/* action buttons */
.ab   { width:27px; height:27px; border-radius:5px; border:none; cursor:pointer; display:flex; align-items:center; justify-content:center; font-size:.76rem; transition:all .14s; }
.ad   { background:rgba(61,255,192,.12); color:var(--green); }
.ad:hover { background:rgba(61,255,192,.25); }
.ar   { background:rgba(255,79,106,.12); color:var(--red); }
.ar:hover { background:rgba(255,79,106,.25); }

/* empty */
.empty { text-align:center; padding:3rem 1rem; }

/* modal */
.overlay { position:fixed; inset:0; background:rgba(7,7,15,.93); z-index:999; display:flex; align-items:center; justify-content:center; padding:2rem; }
.modal   { background:var(--surface); border:1px solid var(--border); border-radius:18px; padding:1.3rem; max-width:86vw; max-height:86vh; overflow:auto; min-width:280px; box-shadow:0 36px 90px rgba(0,0,0,.5); }
.mcls    { width:28px; height:28px; border-radius:7px; background:var(--s2); border:1px solid var(--border); cursor:pointer; color:var(--muted); display:flex; align-items:center; justify-content:center; transition:all .14s; flex-shrink:0; }
.mcls:hover { color:var(--text); }
.mimg { max-width:100%; max-height:66vh; border-radius:9px; display:block; margin:0 auto; }
.mdoc { background:var(--bg); border-radius:9px; padding:1.8rem; text-align:center; display:flex; flex-direction:column; align-items:center; gap:.65rem; }
</style>
