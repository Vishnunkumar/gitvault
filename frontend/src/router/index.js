import { createRouter, createWebHistory } from 'vue-router'
import { useVaultStore } from '../stores/vault.js'

const routes = [
  { path: '/',                   component: () => import('../views/Auth.vue')  },
  { path: '/repos',              component: () => import('../views/Repos.vue') },
  { path: '/vault/:owner/:repo', component: () => import('../views/Vault.vue') },
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to) => {
  if (to.path !== '/' && !useVaultStore().token) return '/'
})

export default router
