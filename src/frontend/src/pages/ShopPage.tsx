import { useEffect, useRef } from 'react'
import { Link, useParams } from 'react-router-dom'
import { getJson, type Floor, type ShopDetail } from '../lib/api'
import { useLang } from '../lib/LanguageContext'
import { priceLabel, shortTime } from '../lib/format'
import { useAsync } from '../lib/useAsync'
import { FloorMap } from '../components/FloorMap'

export function ShopPage() {
  const { slug = '' } = useParams()
  const { lang, t } = useLang()
  const mapSection = useRef<HTMLElement>(null)

  const shop = useAsync(() => getJson<ShopDetail>(`/shops/${slug}/`, { lang }), [slug, lang])

  // Keeps the page of the floor the shop is on, to load its map.
  const floorId = shop.data?.floor.id
  const floors = useAsync(() => getJson<Floor[]>('/floors/', { lang }), [lang])
  const floor = floors.data?.find((f) => f.id === floorId)

  // The "Show on map" link jumps to the map section.
  useEffect(() => {
    if (window.location.hash === '#map') mapSection.current?.scrollIntoView()
  }, [shop.data])

  if (shop.loading) return <p>{t('loading')}</p>
  if (shop.error || !shop.data) return <p role="alert">{t('error')}</p>

  const s = shop.data
  const hours = s.opens_at && s.closes_at ? `${shortTime(s.opens_at)}–${shortTime(s.closes_at)}` : ''

  return (
    <article className="shop-page">
      <Link to="/catalog" className="back">‹ {t('back')}</Link>
      <h1>{s.name}</h1>
      <p className="muted">
        {s.category.name} · {t('floor')} {s.floor.number} · {s.floor.name}
      </p>

      {s.photos.length > 0 && (
        <div className="photo-row">
          {s.photos.map((src) => (
            <img key={src} src={src} alt="" loading="lazy" />
          ))}
        </div>
      )}

      <p>{s.description}</p>

      <ul className="contacts">
        {hours && <li><strong>{t('hours')}:</strong> {hours}</li>}
        {s.phone && <li><strong>{t('phone')}:</strong> <a href={`tel:${s.phone}`}>{s.phone}</a></li>}
        {s.telegram && (
          <li><strong>{t('telegram')}:</strong> <a href={`https://t.me/${s.telegram}`} target="_blank" rel="noopener noreferrer">@{s.telegram}</a></li>
        )}
        {s.instagram && (
          <li><strong>{t('instagram')}:</strong> <a href={s.instagram} target="_blank" rel="noopener noreferrer">{t('instagram')}</a></li>
        )}
        {s.website && (
          <li><strong>{t('website')}:</strong> <a href={s.website} target="_blank" rel="noopener noreferrer">{s.website}</a></li>
        )}
      </ul>

      {s.promotions.length > 0 && (
        <section>
          <h2>{t('promotions')}</h2>
          <ul>
            {s.promotions.map((p) => (
              <li key={p.id}>
                <strong>{p.title}</strong>
                {p.discount_percent && <span> −{p.discount_percent}%</span>}
                <span className="muted"> {t('until')} {new Date(p.ends_at).toLocaleDateString()}</span>
              </li>
            ))}
          </ul>
        </section>
      )}

      {s.items.length > 0 && (
        <section>
          <h2>{t('products')}</h2>
          <ul className="item-list">
            {s.items.map((item) => (
              <li key={item.id}>
                <span>{item.name}</span>
                <span className="price">{priceLabel(item, t)}</span>
                <span className={item.is_available ? 'ok' : 'muted'}>
                  {item.is_available ? t('available') : t('unavailable')}
                </span>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section id="map" ref={mapSection}>
        <h2>{t('floorMap')}</h2>
        {floor?.map_svg ? (
          <FloorMap svgUrl={floor.map_svg} selectedZone={s.zone_id} />
        ) : (
          <p className="muted">{t('mapMissing')}</p>
        )}
      </section>
    </article>
  )
}
