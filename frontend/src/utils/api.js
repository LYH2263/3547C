import axios from 'axios'

const ACCESS_KEY = 'label3547_access_token'
const SESSION_ACCESS_KEY = 'label3547_access_token_session'

const api = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

function readAccessToken() {
  return localStorage.getItem(ACCESS_KEY) || sessionStorage.getItem(SESSION_ACCESS_KEY) || ''
}

api.interceptors.request.use((config) => {
  const token = readAccessToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401) {
      localStorage.removeItem(ACCESS_KEY)
      sessionStorage.removeItem(SESSION_ACCESS_KEY)
    }
    return Promise.reject(error)
  },
)

export default api
export { ACCESS_KEY, SESSION_ACCESS_KEY }
