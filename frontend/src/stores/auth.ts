import { defineStore } from 'pinia'
import { ref } from 'vue'
import { loginApi, refreshApi, fetchMeApi } from '../api/auth'
import type { AdminInfo } from '../api/auth'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('console_token') || '')
  const user = ref<AdminInfo | null>(null)

  async function login(username: string, password: string): Promise<boolean> {
    try {
      const resp = await loginApi(username, password)
      token.value = resp.access_token
      localStorage.setItem('console_token', resp.access_token)
      await fetchUser()
      return true
    } catch {
      return false
    }
  }

  async function fetchUser() {
    try {
      user.value = await fetchMeApi()
    } catch {
      logout()
    }
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('console_token')
  }

  return { token, user, login, fetchUser, logout }
})
