/**
 * useGithub — composable wrapping GitHub REST API calls.
 * All components import from here, keeping fetch logic in one place.
 */
import { useVaultStore } from '../stores/vault.js'

const GH = 'https://api.github.com'

export function useGithub() {
  const store = useVaultStore()

  async function _fetch(path, opts = {}) {
    const res = await fetch(`${GH}${path}`, {
      headers: {
        Authorization: `Bearer ${store.token}`,
        Accept: 'application/vnd.github+json',
        ...(opts.body ? { 'Content-Type': 'application/json' } : {}),
      },
      ...opts,
    })
    if (!res.ok) {
      const e = await res.json().catch(() => ({}))
      throw new Error(e.message || `GitHub ${res.status}`)
    }
    return res.status === 204 ? null : res.json()
  }

  const getUser      = ()          => _fetch('/user')
  const listRepos    = ()          => _fetch('/user/repos?type=private&sort=updated&per_page=100')
  const listVault    = (full)      => _fetch(`/repos/${full}/contents/vault`).catch(() => [])
  const getFile      = (full, name)=> _fetch(`/repos/${full}/contents/vault/${encodeURIComponent(name)}`)
  const createRepo   = (name)      => _fetch('/user/repos', {
    method: 'POST',
    body: JSON.stringify({ name, private: true, auto_init: true, description: '📦 GitVault' }),
  })
  const uploadFile   = (full, name, b64, sha) => _fetch(`/repos/${full}/contents/vault/${encodeURIComponent(name)}`, {
    method: 'PUT',
    body: JSON.stringify({ message: `Upload ${name}`, content: b64, ...(sha ? { sha } : {}) }),
  })
  const deleteFile   = (full, name, sha) => _fetch(`/repos/${full}/contents/vault/${encodeURIComponent(name)}`, {
    method: 'DELETE',
    body: JSON.stringify({ message: `Delete ${name}`, sha }),
  })

  return { getUser, listRepos, listVault, getFile, createRepo, uploadFile, deleteFile }
}
