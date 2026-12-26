import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from 'react'
import { api, onSessionEnded, refreshAccessToken, setAccessToken, type User } from './api'

type Session = User & { access: string }
type AuthValue = {
  user: User | null
  // False until the first "who am I" answer, so pages do not flash a login form.
  ready: boolean
  login: (phone: string, password: string) => Promise<User>
  register: (data: { phone: string; password: string; email?: string; name?: string }) => Promise<User>
  logout: () => Promise<void>
  setUser: (user: User) => void
  reloadUser: () => Promise<void>
}

const AuthContext = createContext<AuthValue | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [ready, setReady] = useState(false)

  const reloadUser = useCallback(async () => {
    setUser(await api<User>('auth/me/'))
  }, [])

  useEffect(() => {
    onSessionEnded(() => setUser(null))
    refreshAccessToken()
      .then((ok) => (ok ? reloadUser() : undefined))
      .catch(() => undefined)
      .finally(() => setReady(true))
  }, [reloadUser])

  const takeSession = ({ access, ...profile }: Session) => {
    setAccessToken(access)
    setUser(profile)
    return profile
  }

  const value: AuthValue = {
    user,
    ready,
    setUser,
    reloadUser,
    login: async (phone, password) =>
      takeSession(await api<Session>('auth/login/', { method: 'POST', body: { phone, password } })),
    register: async (body) => takeSession(await api<Session>('auth/register/', { method: 'POST', body })),
    logout: async () => {
      await api('auth/logout/', { method: 'POST' })
      setAccessToken(null)
      setUser(null)
    },
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth(): AuthValue {
  const value = useContext(AuthContext)
  if (!value) throw new Error('useAuth must be used inside AuthProvider')
  return value
}
