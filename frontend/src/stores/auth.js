import { defineStore } from 'pinia'

import api, { ACCESS_KEY, SESSION_ACCESS_KEY } from '../utils/api'

const REFRESH_KEY = 'label3547_refresh_token'
const SESSION_REFRESH_KEY = 'label3547_refresh_token_session'
const USER_KEY = 'label3547_user'
const SESSION_USER_KEY = 'label3547_user_session'

const roleRouteMap = {
  super_admin: '/admin',
  academic_admin: '/admin',
  teacher: '/teacher',
  student: '/student',
  counselor: '/counselor',
}

function readStoredAuth() {
  const localAccess = localStorage.getItem(ACCESS_KEY)
  const sessionAccess = sessionStorage.getItem(SESSION_ACCESS_KEY)

  if (localAccess) {
    return {
      access: localAccess,
      refresh: localStorage.getItem(REFRESH_KEY) || '',
      user: JSON.parse(localStorage.getItem(USER_KEY) || 'null'),
      rememberMe: true,
    }
  }

  if (sessionAccess) {
    return {
      access: sessionAccess,
      refresh: sessionStorage.getItem(SESSION_REFRESH_KEY) || '',
      user: JSON.parse(sessionStorage.getItem(SESSION_USER_KEY) || 'null'),
      rememberMe: false,
    }
  }

  return { access: '', refresh: '', user: null, rememberMe: false }
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    accessToken: '',
    refreshToken: '',
    user: null,
    rememberMe: false,
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.accessToken && state.user),
    role: (state) => state.user?.role || '',
    displayName: (state) => state.user?.first_name || '',
  },
  actions: {
    bootstrap() {
      const payload = readStoredAuth()
      this.accessToken = payload.access
      this.refreshToken = payload.refresh
      this.user = payload.user
      this.rememberMe = payload.rememberMe
    },
    landingRoute() {
      return roleRouteMap[this.role] || '/dashboard'
    },
    persist() {
      const storage = this.rememberMe ? localStorage : sessionStorage
      const otherStorage = this.rememberMe ? sessionStorage : localStorage

      otherStorage.removeItem(ACCESS_KEY)
      otherStorage.removeItem(REFRESH_KEY)
      otherStorage.removeItem(USER_KEY)
      otherStorage.removeItem(SESSION_ACCESS_KEY)
      otherStorage.removeItem(SESSION_REFRESH_KEY)
      otherStorage.removeItem(SESSION_USER_KEY)

      if (this.rememberMe) {
        storage.setItem(ACCESS_KEY, this.accessToken)
        storage.setItem(REFRESH_KEY, this.refreshToken)
        storage.setItem(USER_KEY, JSON.stringify(this.user))
      } else {
        storage.setItem(SESSION_ACCESS_KEY, this.accessToken)
        storage.setItem(SESSION_REFRESH_KEY, this.refreshToken)
        storage.setItem(SESSION_USER_KEY, JSON.stringify(this.user))
      }
    },
    async login(payload) {
      const { data } = await api.post('/users/auth/login/', payload)
      this.accessToken = data.access
      this.refreshToken = data.refresh
      this.user = data.user
      this.rememberMe = Boolean(data.remember_me)
      this.persist()
      return data
    },
    async fetchMe() {
      if (!this.accessToken) {
        return null
      }
      const { data } = await api.get('/users/auth/me/')
      this.user = data
      this.persist()
      return data
    },
    async logout() {
      try {
        if (this.refreshToken) {
          await api.post('/users/auth/logout/', { refresh: this.refreshToken })
        }
      } catch (_error) {}
      this.accessToken = ''
      this.refreshToken = ''
      this.user = null
      this.rememberMe = false

      localStorage.removeItem(ACCESS_KEY)
      localStorage.removeItem(REFRESH_KEY)
      localStorage.removeItem(USER_KEY)
      sessionStorage.removeItem(SESSION_ACCESS_KEY)
      sessionStorage.removeItem(SESSION_REFRESH_KEY)
      sessionStorage.removeItem(SESSION_USER_KEY)
    },
  },
})
