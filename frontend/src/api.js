import axios from 'axios'

const TOKEN_KEY = 'cw-token'

export const getToken = () => {
  try { return localStorage.getItem(TOKEN_KEY) } catch { return null }
}
export const setToken = (t) => {
  try { t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY) } catch { /* storage unavailable */ }
}

const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api' })

api.interceptors.request.use((config) => {
  const t = getToken()
  if (t) config.headers.Authorization = `Bearer ${t}`
  return config
})

api.interceptors.response.use(
  (r) => r,
  (err) => {
    const url = err.config?.url || ''
    const isAuthCall = url.startsWith('/auth/login') || url.startsWith('/auth/register')
    if (err.response?.status === 401 && !isAuthCall) {
      setToken(null)
      window.dispatchEvent(new Event('cw-unauthorized'))
    }
    return Promise.reject(err)
  },
)

/** Turn any API error into a readable message. */
export function errorMessage(err, fallback = 'Something went wrong. Please try again.') {
  const d = err?.response?.data?.detail
  if (typeof d === 'string') return d
  if (Array.isArray(d)) return d.map((e) => (e.msg || '').replace(/^Value error, /, '')).filter(Boolean).join('. ') || fallback
  if (!err?.response) return 'Cannot reach the server. Check your connection.'
  return fallback
}

export default api
