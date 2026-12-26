import { Link } from 'react-router-dom'
import type { Promotion, Shop } from '../lib/api'
import { dateText, isOpenNow } from '../lib/format'
import { useLang } from '../lib/lang'
import { Picture } from './ui'

export function ShopMeta({ shop }: { shop: Shop }) {
  const { t } = useLang()
  const open = isOpenNow(shop.opens_at, shop.closes_at)
  return (
    <span className="meta">
      {shop.category.name} · {shop.floor.name}
      {open !== null && <> · <span className={open ? 'open' : 'closed'}>{t(open ? 'open' : 'closed')}</span></>}
    </span>
  )
}

export function ShopCard({ shop }: { shop: Shop }) {
  return (
    <Link to={`/shops/${shop.slug}`} className="card shop-card">
      <Picture src={shop.photo} name={shop.name} />
      <h3>{shop.name}</h3>
      <ShopMeta shop={shop} />
    </Link>
  )
}

export function ShopRow({ shop }: { shop: Shop }) {
  return (
    <Link to={`/shops/${shop.slug}`} className="card shop-row">
      <Picture src={shop.photo} name={shop.name} />
      <span>
        <strong>{shop.name}</strong>
        <ShopMeta shop={shop} />
      </span>
    </Link>
  )
}

export function PromoCard({ promo }: { promo: Promotion }) {
  const { t, lang } = useLang()
  return (
    <Link to={`/shops/${promo.shop.slug}`} className="promo-card">
      {promo.banner && <img src={promo.banner} alt="" loading="lazy" />}
      <span className="promo-text">
        {promo.discount_percent ? <b>−{promo.discount_percent}%</b> : null}
        <span>{promo.title}</span>
        <small>{promo.shop.name} · {t('until', { date: dateText(lang, promo.ends_at) })}</small>
      </span>
    </Link>
  )
}
