import { Link, useParams } from 'react-router-dom'
import { api, type Order } from '../lib/api'
import { dateText, money, priceText } from '../lib/format'
import { useLang } from '../lib/lang'
import { useAsync } from '../lib/useAsync'
import { Empty, ErrorBox, Loading, Picture } from '../components/ui'

function Status({ status }: { status: Order['status'] }) {
  const { t } = useLang()
  return <span className={`badge status-${status}`}>{t(`status_${status}`)}</span>
}

export function OrdersPage() {
  const { t, lang } = useLang()
  const { data, error, loading, reload } = useAsync(() => api<Order[]>('orders/', { lang }), `orders|${lang}`)
  return (
    <>
      <h1>{t('orders')}</h1>
      {loading && <Loading />}
      <ErrorBox error={error} onRetry={reload} />
      {data?.length === 0 && <Empty>{t('noOrders')} <Link to="/shops">{t('toShops')} →</Link></Empty>}
      <div className="stack">
        {data?.map((order) => (
          <Link key={order.id} to={`/orders/${order.id}`} className="card order-row">
            <span><strong>{order.number}</strong><span className="meta">{order.shop.name} · {dateText(lang, order.created_at)}</span></span>
            <Status status={order.status} />
            <strong>{money(t, order.total)}{order.has_unpriced_items && ' +'}</strong>
          </Link>
        ))}
      </div>
    </>
  )
}

export function OrderPage() {
  const { id = '' } = useParams()
  const { t, lang } = useLang()
  const { data: order, error, loading, reload } = useAsync(() => api<Order>(`orders/${encodeURIComponent(id)}/`, { lang }), `${id}|${lang}`)
  if (loading && !order) return <Loading />
  if (!order) return <ErrorBox error={error} onRetry={reload} />
  return (
    <>
      <p className="crumbs"><Link to="/orders">{t('orders')}</Link> / {order.number}</p>
      <h1>{t('order')} {order.number} <Status status={order.status} /></h1>
      <div className="card cart-shop">
        <h2>{order.shop.slug ? <Link to={`/shops/${order.shop.slug}`}>{order.shop.name}</Link> : order.shop.name}</h2>
        <p className="meta">{dateText(lang, order.created_at)}</p>
        {order.shop.floor && (
          <p>📍 {order.shop.floor.name} · <Link to={`/map?floor=${order.shop.floor.number}&shop=${order.shop.slug}`}>{t('seeOnMap')}</Link></p>
        )}
        <ul>
          {order.lines.map((line, i) => (
            <li key={i} className="line">
              <Picture src={line.image} name={line.name} />
              <div className="line-name">
                {line.name}
                <span className="meta">{priceText(t, line.price_type, line.unit_price)} × {line.quantity}</span>
              </div>
              <strong>{line.unit_price === null ? '—' : money(t, line.unit_price * line.quantity)}</strong>
            </li>
          ))}
        </ul>
        <h2>{t('total')}: {money(t, order.total)}</h2>
        {order.has_unpriced_items && <p className="notice notice-gold">{t('unpricedNote')}</p>}
        <button type="button" className="btn btn-ghost" onClick={reload}>{t('iVerified')}</button>
      </div>
    </>
  )
}
