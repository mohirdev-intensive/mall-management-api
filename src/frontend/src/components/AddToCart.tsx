import { useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import type { Item } from '../lib/api'
import { useAuth } from '../lib/auth'
import { useCart } from '../lib/cart'
import { useLang } from '../lib/lang'

export function canOrder(item: Item): boolean {
  return item.is_available && item.sellable_quantity !== 0
}

export function AddToCart({ item }: { item: Item }) {
  const { t, errorText } = useLang()
  const { user } = useAuth()
  const { add } = useCart()
  const navigate = useNavigate()
  const location = useLocation()
  const [state, setState] = useState<'idle' | 'busy' | 'done'>('idle')
  const [error, setError] = useState<unknown>(null)

  if (!canOrder(item)) {
    return <button type="button" className="btn btn-ghost" disabled>{t('outOfStock')}</button>
  }

  const click = async () => {
    const from = location.pathname + location.search
    if (!user) return navigate('/login', { state: { from } })
    if (!user.can_buy) return navigate('/verify', { state: { from } })
    setState('busy')
    setError(null)
    try {
      await add(item.id)
      setState('done')
      setTimeout(() => setState('idle'), 2000)
    } catch (e) {
      setError(e)
      setState('idle')
    }
  }

  return (
    <>
      <button type="button" className="btn" onClick={click} disabled={state === 'busy'} aria-live="polite">
        {t(state === 'done' ? 'added' : 'addToCart')}
      </button>
      {Boolean(error) && <small className="field-error" role="alert">{errorText(error)}</small>}
    </>
  )
}
