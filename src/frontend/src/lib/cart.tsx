import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from 'react'
import { api, type Cart } from './api'
import { useAuth } from './auth'
import { useLang } from './lang'

type CartValue = {
  cart: Cart | null
  error: unknown
  count: number
  reload: () => Promise<void>
  add: (itemId: string) => Promise<void>
  setQuantity: (itemId: string, quantity: number) => Promise<void>
  remove: (itemId: string) => Promise<void>
}

const CartContext = createContext<CartValue | null>(null)

export function CartProvider({ children }: { children: ReactNode }) {
  const { user } = useAuth()
  const { lang } = useLang()
  const [cart, setCart] = useState<Cart | null>(null)
  const [error, setError] = useState<unknown>(null)
  const userId = user?.can_buy ? user.id : null

  const reload = useCallback(async () => {
    setError(null)
    if (!userId) return setCart(null)
    try {
      setCart(await api<Cart>('cart/', { lang }))
    } catch (e) {
      setError(e)
    }
  }, [userId, lang])

  useEffect(() => {
    void reload()
  }, [reload])

  const lines = cart?.shops.flatMap((group) => group.lines) ?? []

  const value: CartValue = {
    cart,
    error,
    reload,
    count: lines.reduce((sum, line) => sum + line.quantity, 0),
    add: async (itemId) => {
      // POST replaces the quantity, so the old one is read from the server first.
      const fresh = await api<Cart>('cart/', { lang })
      const old = fresh.shops.flatMap((g) => g.lines).find((line) => line.item_id === itemId)?.quantity ?? 0
      setCart(await api<Cart>('cart/items/', { method: 'POST', lang, body: { item: itemId, quantity: old + 1 } }))
    },
    setQuantity: async (itemId, quantity) => {
      setCart(await api<Cart>(`cart/items/${itemId}/`, { method: 'PATCH', lang, body: { quantity } }))
    },
    remove: async (itemId) => {
      setCart(await api<Cart>(`cart/items/${itemId}/`, { method: 'DELETE', lang }))
    },
  }

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>
}

export function useCart(): CartValue {
  const value = useContext(CartContext)
  if (!value) throw new Error('useCart must be used inside CartProvider')
  return value
}
