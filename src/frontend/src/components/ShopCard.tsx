import { Link } from 'react-router-dom'
import type { ShopListItem } from '../lib/api'
import { useLang } from '../lib/LanguageContext'
import { shortTime } from '../lib/format'

export function ShopCard({ shop }: { shop: ShopListItem }) {
  const { t } = useLang()
  const hours = shop.opens_at && shop.closes_at ? `${shortTime(shop.opens_at)}–${shortTime(shop.closes_at)}` : ''

  return (
    <article className="shop-card">
      {shop.photo ? (
        <img src={shop.photo} alt="" loading="lazy" />
      ) : (
        <div className="shop-card__placeholder" aria-hidden="true" />
      )}
      <div className="shop-card__body">
        <h3><Link to={`/shops/${shop.slug}`}>{shop.name}</Link></h3>
        <p className="muted">
          {shop.category.name} · {t('floor')} {shop.floor.number}
        </p>
        {hours && <p className="muted">{t('hours')}: {hours}</p>}
        <Link to={`/shops/${shop.slug}#map`} className="map-link">{t('showOnMap')}</Link>
      </div>
    </article>
  )
}
