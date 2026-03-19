import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useVaultStore = defineStore('vault', () => {
  const token = ref(localStorage.getItem('gv_token') || '')
  const user  = ref(null)
  const repo  = ref(null)

  const setToken = (t) => { token.value = t; localStorage.setItem('gv_token', t) }
  const setUser  = (u) => { user.value  = u }
  const setRepo  = (r) => { repo.value  = r }
  const logout   = ()  => { token.value = ''; user.value = null; repo.value = null; localStorage.removeItem('gv_token') }

  return { token, user, repo, setToken, setUser, setRepo, logout }
})
