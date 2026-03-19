/**
 * useUpload — handles file reading, uploading to GitHub, and progress tracking.
 */
import { ref } from 'vue'
import { useGithub } from './useGithub.js'

export function useUpload(repoFull, onDone) {
  const queue  = ref([])   // [{ id, name, pct }]
  const github = useGithub()

  function readBase64(file) {
    return new Promise((res, rej) => {
      const r = new FileReader()
      r.onload  = () => res(r.result.split(',')[1])
      r.onerror = () => rej(new Error('Read failed'))
      r.readAsDataURL(file)
    })
  }

  async function upload(file) {
    const id   = `u${Date.now()}`
    const item = { id, name: file.name, pct: 0 }
    queue.value.push(item)

    const set = (p) => { const i = queue.value.find(u => u.id === id); if (i) i.pct = p }

    try {
      const b64  = await readBase64(file);  set(40)
      let sha
      try { const ex = await github.getFile(repoFull.value, file.name); sha = ex.sha } catch (_) {}
      await github.uploadFile(repoFull.value, file.name, b64, sha);     set(100)
      setTimeout(() => { queue.value = queue.value.filter(u => u.id !== id) }, 800)
      onDone(file)
    } catch (e) {
      queue.value = queue.value.filter(u => u.id !== id)
      throw e
    }
  }

  const uploadMany = (files) => Array.from(files).map(upload)

  return { queue, upload, uploadMany }
}
