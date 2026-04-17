import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'
import type { LoginParams, RegisterParams } from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('access_token') || '')
  const userInfo = ref<any>(JSON.parse(localStorage.getItem('user_info') || 'null'))

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => userInfo.value?.role === 'admin')
  const username = computed(() => userInfo.value?.username || '')

  async function login(params: LoginParams) {
    const res: any = await authApi.login(params)
    if (res?.code === 200 && res?.data) {
      const accessToken = res.data.accessToken ?? res.data.access_token
      const user = res.data.user ?? (res.data.id ? res.data : null)
      if (accessToken) {
        token.value = accessToken
        userInfo.value = user
        localStorage.setItem('access_token', accessToken)
        localStorage.setItem('user_info', JSON.stringify(user || {}))
      }
    }
    return res
  }

  async function register(params: RegisterParams) {
    const res: any = await authApi.register(params)
    return res
  }

  async function fetchProfile() {
    const res: any = await authApi.getProfile()
    if (res.code === 200) {
      userInfo.value = res.data
      localStorage.setItem('user_info', JSON.stringify(res.data))
    }
    return res
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('user_info')
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    isAdmin,
    username,
    login,
    register,
    fetchProfile,
    logout,
  }
})
