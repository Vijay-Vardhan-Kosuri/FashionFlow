import React, { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { api } from '@/services/api'
import type { User } from '@/types'

interface AuthContextValue {
  user: User | null
  loading: boolean
  login: (email: string, password: string) => Promise<User>
  register: (payload: {
    email: string
    first_name: string
    last_name: string
    phone?: string
    password: string
    password_confirm: string
  }) => Promise<User>
  logout: () => Promise<void>
  refreshUser: () => Promise<void>
  hasPermission: (code: string) => boolean
  hasAnyPermission: (codes: string[]) => boolean
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  const refreshUser = useCallback(async () => {
    const token = localStorage.getItem('ff_access_token')
    if (!token) {
      setUser(null)
      setLoading(false)
      return
    }
    try {
      const res = await api.get<User>('/auth/me/')
      setUser(res.data)
    } catch {
      localStorage.removeItem('ff_access_token')
      localStorage.removeItem('ff_refresh_token')
      setUser(null)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    refreshUser()
  }, [refreshUser])

  const login = async (email: string, password: string): Promise<User> => {
    const res = await api.post('/auth/login/', { email, password })
    if (!res.data?.access || !res.data?.user) {
      throw new Error(
        'Unexpected login response from server. Make sure the Django backend is running on http://127.0.0.1:8000.'
      )
    }
    localStorage.setItem('ff_access_token', res.data.access)
    if (res.data.refresh) {
      localStorage.setItem('ff_refresh_token', res.data.refresh)
    }
    if (res.data.session_id) {
      localStorage.setItem('ff_session_id', String(res.data.session_id))
    }
    setUser(res.data.user)
    return res.data.user
  }

  const register = async (payload: {
    email: string
    first_name: string
    last_name: string
    phone?: string
    password: string
    password_confirm: string
  }): Promise<User> => {
    const res = await api.post('/auth/register/', payload)
    if (!res.data?.access || !res.data?.user) {
      throw new Error('Unexpected registration response from server.')
    }
    localStorage.setItem('ff_access_token', res.data.access)
    if (res.data.refresh) {
      localStorage.setItem('ff_refresh_token', res.data.refresh)
    }
    setUser(res.data.user)
    return res.data.user
  }

  const logout = async () => {
    const refresh = localStorage.getItem('ff_refresh_token')
    const session_id = localStorage.getItem('ff_session_id')
    try {
      await api.post('/auth/logout/', { refresh, session_id })
    } catch {
      // Ignore network errors during logout
    }
    localStorage.removeItem('ff_access_token')
    localStorage.removeItem('ff_refresh_token')
    localStorage.removeItem('ff_session_id')
    setUser(null)
  }

  const hasPermission = useCallback(
    (code: string) => {
      if (!user) return false
      if (user.is_superuser) return true
      if (user.roles?.some((r) => r.role__code === 'super_admin')) return true
      return user.permissions?.includes(code) ?? false
    },
    [user]
  )

  const hasAnyPermission = useCallback(
    (codes: string[]) => codes.some((c) => hasPermission(c)),
    [hasPermission]
  )

  return (
    <AuthContext.Provider
      value={{ user, loading, login, register, logout, refreshUser, hasPermission, hasAnyPermission }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
