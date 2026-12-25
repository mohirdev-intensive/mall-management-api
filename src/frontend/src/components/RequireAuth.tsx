import type { ReactNode } from 'react'
import { Navigate, useLocation } from 'react-router-dom'
import { useAuth } from '../lib/auth'
import { Loading } from './ui'

// Guests go to login. With `buyer`, unverified accounts go to verification.
export function RequireAuth({ children, buyer = false }: { children: ReactNode; buyer?: boolean }) {
  const { user, ready } = useAuth()
  const location = useLocation()
  const state = { from: location.pathname + location.search }
  if (!ready) return <Loading />
  if (!user) return <Navigate to="/login" state={state} replace />
  if (buyer && !user.can_buy) return <Navigate to="/verify" state={state} replace />
  return children
}
