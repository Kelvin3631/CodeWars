import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import api, { getToken, setToken } from '../api'

const AuthContext = createContext(null)
export const useAuth = () => useContext(AuthContext)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(!!getToken())

  const logout = useCallback(() => {
    setToken(null)
    setUser(null)
  }, [])

  useEffect(() => {
    if (!getToken()) return
    api.get('/auth/me')
      .then((r) => setUser(r.data))
      .catch(() => setToken(null))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    window.addEventListener('cw-unauthorized', logout)
    return () => window.removeEventListener('cw-unauthorized', logout)
  }, [logout])

  const authenticate = (data) => {
    setToken(data.access_token)
    setUser(data.user)
  }

  const login = async (identifier, password) => authenticate((await api.post('/auth/login', { identifier, password })).data)
  const register = async (payload) => authenticate((await api.post('/auth/register', payload)).data)

  return (
    <AuthContext.Provider value={{ user, setUser, loading, login, register, logout, authenticate }}>
      {children}
    </AuthContext.Provider>
  )
}
