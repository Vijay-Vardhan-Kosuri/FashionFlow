import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1'

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('ff_access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

let isRefreshing = false
let pendingQueue: Array<(token: string | null) => void> = []

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config
    if (error.response?.status === 401 && !original._retry && !original.url?.includes('/auth/login/')) {
      original._retry = true
      const refresh = localStorage.getItem('ff_refresh_token')
      if (!refresh) {
        localStorage.removeItem('ff_access_token')
        return Promise.reject(error)
      }
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          pendingQueue.push((newToken) => {
            if (!newToken) return reject(error)
            original.headers.Authorization = `Bearer ${newToken}`
            resolve(api(original))
          })
        })
      }
      isRefreshing = true
      try {
        const res = await axios.post(`${API_BASE_URL}/auth/token/refresh/`, { refresh })
        const newAccess = res.data.access
        localStorage.setItem('ff_access_token', newAccess)
        if (res.data.refresh) {
          localStorage.setItem('ff_refresh_token', res.data.refresh)
        }
        pendingQueue.forEach((cb) => cb(newAccess))
        pendingQueue = []
        original.headers.Authorization = `Bearer ${newAccess}`
        return api(original)
      } catch (refreshErr) {
        pendingQueue.forEach((cb) => cb(null))
        pendingQueue = []
        localStorage.removeItem('ff_access_token')
        localStorage.removeItem('ff_refresh_token')
        return Promise.reject(refreshErr)
      } finally {
        isRefreshing = false
      }
    }
    return Promise.reject(error)
  }
)

export function unpackList<T>(data: { results?: T[] } | T[]): T[] {
  if (Array.isArray(data)) return data
  return data?.results ?? []
}
