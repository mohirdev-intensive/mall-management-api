import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, type CartLine, type Order } from '../lib/api'
import { useCart } from '../lib/cart'
import { money, priceText } from '../lib/format'
import { translateServer } from '../lib/i18n'
import { useLang } from '../lib/lang'
import { CodeField, Form } from '../components/Form'
import { Empty, ErrorBox, Loading, Picture } from '../components/ui'

function Line({ line }: { line: CartLine }) {
  const { t } = useLang()
  const { setQuantity, remove } = useCart()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<unknown>(null)
  const run = async (action: () => Promise<void>) => {
    setBusy(true)
    setError(null)
    try {
      await action()
    } catch (e) {
      setError(e)
    } finally {
      setBusy(false)
    }
  }
  return (
    <li className="line">
      <Picture src={line.image} name={line.name} />
      <div className="line-name">
        <Link to={`/items/${line.item_id}`}>{line.name}</Link>
        <span className="meta">{priceText(t, line.price_type, line.unit_price)}</span>
        {line.problem && <span className="field-error">⚠ {translateServer(t, line.problem)}</span>}
      </div>
      <div className="qty">
        <button type="button" disabled={busy || line.quantity <= 1} onClick={() => run(() => setQuantity(line.item_id, line.quantity - 1))} aria-label="−1">−</button>
        <span>{line.quantity}</span>
        <button type="button" disabled={busy || line.quantity >= 999} onClick={() => run(() => setQuantity(line.item_id, line.quantity + 1))} aria-label="+1">+</button>
      </div>
      <strong>{line.line_total === null ? '—' : money(t, line.line_total)}</strong>
      <button type="button" className="btn btn-danger btn-small" disabled={busy} onClick={() => run(() => remove(line.item_id))}>{t('remove')}</button>
      <ErrorBox error={error} />
    </li>
  )
}

export function CartPage() {
  const { t, lang } = useLang()
  const { cart, error, reload } = useCart()
  const [channel, setChannel] = useState<'telegram' | 'email' | null>(null)
  const [code, setCode] = useState('')
  const [placed, setPlaced] = useState<Order[] | null>(null)

  // The cart may have changed on the bot or in another tab.
  useEffect(() => {
    void reload()
  }, [reload])

  const sendCode = async () => {
    const data = await api<{ channel: 'telegram' | 'email' }>('cart/checkout/code/', { method: 'POST' })
    setChannel(data.channel)
  }

  if (placed) {
    return (
      <div className="auth card">
        <h1>{t('orderPlaced')}</h1>
        <ul>{placed.map((o) => <li key={o.id}><Link to={`/orders/${o.id}`}>{o.number}</Link> · {o.shop.name}</li>)}</ul>
        <Link className="btn" to="/orders">{t('orders')}</Link>
      </div>
    )
  }
  if (!cart) return error ? <ErrorBox error={error} onRetry={reload} /> : <Loading />
  if (cart.shops.length === 0) {
    return (
      <>
        <h1>{t('cart')}</h1>
        <Empty>{t('emptyCart')}</Empty>
        <p className="center"><Link className="btn" to="/shops">{t('toShops')}</Link></p>
      </>
    )
  }

  return (
    <>
      <h1>{t('cart')}</h1>
      <div className="cart-layout">
        <div>
          {cart.shops.map((group) => (
            <section key={group.shop.id} className="card cart-shop">
              <h2><Link to={`/shops/${group.shop.slug}`}>{group.shop.name}</Link></h2>
              <ul>{group.lines.map((line) => <Line key={line.id} line={line} />)}</ul>
            </section>
          ))}
        </div>
        <aside className="card summary">
          <h2>{t('total')}: {money(t, cart.total)}</h2>
          {cart.has_unpriced && <p className="notice notice-gold">{t('unpricedNote')}</p>}
          <p className="meta">{t('splitNote')}</p>
          {!channel ? (
            <Form key={`code-${lang}`} submit={t('placeOrder')} onSubmit={sendCode} />
          ) : (
            <>
              <p className="notice notice-ok">{t(channel === 'telegram' ? 'codeSentTelegram' : 'codeSentEmail')}</p>
              <Form submit={t('confirm')} onSubmit={async () => {
                const orders = await api<Order[]>('cart/checkout/', { method: 'POST', lang, body: { code } })
                setPlaced(orders)
                await reload()
              }}>
                <CodeField label={t('code')} value={code} onChange={setCode} />
              </Form>
              <Form submit={t('resend')} onSubmit={sendCode} />
            </>
          )}
        </aside>
      </div>
    </>
  )
}
