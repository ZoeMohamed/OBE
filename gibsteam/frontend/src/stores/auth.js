import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { loginDosen, loginMahasiswa, logout as apiLogout, refreshToken, axiosInstance } from '@/api'
const api = axiosInstance

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || null)
  const user = ref(JSON.parse(localStorage.getItem('user')) || null)
  const isLoading = ref(false)
  const error = ref(null)

  /**
   * Safely decodes a JWT payload without throwing exceptions on invalid formats.
   * @param {string} t - The JWT token to decode.
   * @returns {Object|null} The decoded payload, or null if decoding fails.
   */
  function decodePayload(t) {
    try {
      return JSON.parse(atob(t.split('.')[1]))
    } catch (e) {
      return null
    }
  }

  function isTokenValid(t) {
    if (!t) return false
    const p = decodePayload(t)
    if (!p || !p.exp) return false
    const now = Math.floor(Date.now() / 1000)
    return p.exp > now
  }

  const isAuthenticated = computed(() => isTokenValid(token.value))

  function setAuthHeader(t) {
    if (t) {
      api.defaults.headers.common['Authorization'] = `Bearer ${t}`
    } else {
      delete api.defaults.headers.common['Authorization']
    }
  }

  if (isTokenValid(token.value)) setAuthHeader(token.value)

  /**
   * Authenticates a user and establishes a session.
   * @param {Object} credentials - The login credentials.
   * @param {string} [role='dosen'] - The role of the user attempting to log in.
   * @returns {Promise<{success: boolean, error?: string}>} The result of the authentication attempt.
   */
  async function login(credentials, role = 'dosen') {
    isLoading.value = true
    error.value = null

    try {
      const loginApi = role === 'mahasiswa' ? loginMahasiswa : loginDosen
      const response = await loginApi(credentials)

      const accessToken = response.data.accessToken || response.data.token
      const respUser = response.data.user

      if (!accessToken) {
        throw new Error('No access token returned from server')
      }

      const normalizedUser = {
        nip: respUser.nip || null,
        nim: respUser.nim || null,
        name: respUser.nama || respUser.name,
        role: respUser.role?.toLowerCase() || 'user',
        email: respUser.email || null
      }

      token.value = accessToken
      user.value = normalizedUser

      localStorage.setItem('token', token.value)
      localStorage.setItem('user', JSON.stringify(user.value))

      setAuthHeader(token.value)

      return { success: true }
    } catch (err) {
      const serverMsg = err?.response?.data?.message || err?.response?.data?.error || null
      error.value = serverMsg || 'Username atau password salah'
      return { success: false, error: error.value }
    } finally {
      isLoading.value = false
    }
  }

  async function refresh() {
    if (token.value) return true
    return false
  }

  /**
   * Terminates the current session and clears local authentication data.
   */
  async function logout() {
    isLoading.value = true

    token.value = null
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    setAuthHeader(null)
    isLoading.value = false

    try {
      await apiLogout()
    } catch (err) {
    } finally {
      token.value = null
      user.value = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      setAuthHeader(null)
      isLoading.value = false
    }
  }

  /**
   * Restores session from localStorage. Called once on app startup before mount.
   * Route guards rely on the result to determine redirect behavior.
   * @returns {Promise<boolean>} True if a valid session was restored.
   */
  async function checkAuth() {
    const storedToken = localStorage.getItem('token')
    const storedUser = localStorage.getItem('user')

    if (storedToken && storedUser) {
      try {
        token.value = storedToken
        user.value = JSON.parse(storedUser)
        setAuthHeader(storedToken)
        return true
      } catch (error) {
        token.value = null
        user.value = null
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        setAuthHeader(null)
        return false
      }
    }

    return false
  }

  return {
    token,
    user,
    isLoading,
    error,
    isAuthenticated,
    login,
    logout,
    checkAuth,
  }
})
