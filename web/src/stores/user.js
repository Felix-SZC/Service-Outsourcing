import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

const TOKEN_KEY = 'lingyun_token'
const USER_KEY = 'lingyun_user'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem(TOKEN_KEY) || '')
  const profile = ref(JSON.parse(localStorage.getItem(USER_KEY) || 'null'))

  const isLoggedIn = computed(() => Boolean(token.value))
  const isAdmin = computed(() => profile.value?.role === 'admin')

  function login(payload) {
    token.value = payload.token || 'demo-token'
    profile.value = {
      username: payload.username || '访客',
      role: payload.role === 'admin' ? 'admin' : 'user',
    }
    localStorage.setItem(TOKEN_KEY, token.value)
    localStorage.setItem(USER_KEY, JSON.stringify(profile.value))
  }

  function logout() {
    token.value = ''
    profile.value = null
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
  }

  return { token, profile, isLoggedIn, isAdmin, login, logout }
})
