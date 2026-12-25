import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api, type Item, type ShopDetail } from '../lib/api'
import { dateText, hoursText, priceText, safeUrl } from '../lib/format'
import { useLang } from '../lib/lang'
import { useAsync } from '../lib/useAsync'
import { AddToCart, canOrder } from '../components/AddToCart'
import { Comments } from '../components/Comments'
import { InstagramGrid, ReelStrip, VideoList } from '../components/media'
import { Empty, ErrorBox, Loading, Picture, SectionHead } from '../components/ui'

// How many Instagram posts fit beside the details; the rest are listed lower.
const BESIDE = 3
const telegramUrl = (name: string) => (name ? `https://t.me/${encodeURIComponent(name)}` : undefined)

export function ShopPage() {
  const { slug = '' } = useParams()
  const { lang, t } = useLang()
  const { data: shop, error, loading, reload } = useAsync(() => api<ShopDetail>(`shops/${encodeURIComponent(slug)}/`, { lang }), `${slug}|${lang}`)
  const [photo, setPhoto] = useState(0)
  const [copied, setCopied] = useState(false)

  if (loading && !shop) return <Loading />
  if (!shop) return <ErrorBox error={error} onRetry={reload} />

  const hours = hoursText(shop.opens_at, shop.closes_at)
  const main = shop.photos[photo] ?? shop.photos[0]
  const contact = shop.phone ? `tel:${shop.phone}` : (telegramUrl(shop.telegram) ?? safeUrl(shop.instagram))

  const share = async () => {
    try {
      if (navigator.share) await navigator.share({ title: shop.name, url: location.href })
      else {
        await navigator.clipboard.writeText(location.href)
        setCopied(true)
      }
    } catch {
      // The visitor closed the share dialog.
    }
  }

  const action = (item: Item) => {
    if (item.price_type === 'ask' && canOrder(item) && contact) {
      return (
        <>
          <AddToCart item={item} />
          <a className="btn btn-ghost" href={contact}>{t('contactShop')}</a>
        </>
      )
    }
    return <AddToCart item={item} />
  }

  return (
    <>
      <p className="crumbs">
        <Link to="/shops">{t('shops')}</Link> / <Link to={`/shops?category=${shop.category.slug}`}>{shop.category.name}</Link> / {shop.name}
      </p>
      <div className="shop-top">
        <div>
          <Picture src={main} name={shop.name} className="shop-photo" />
          {shop.photos.length > 1 && (
            <div className="thumbs">
              {shop.photos.map((src, i) => (
                <button type="button" key={src} className={i === photo ? 'active' : ''} onClick={() => setPhoto(i)} aria-label={`${t('photos')} ${i + 1}`}>
                  <img src={src} alt="" />
                </button>
              ))}
            </div>
          )}
        </div>
        <div className="shop-info">
          <h1>{shop.name}</h1>
          {shop.description && <p className="pre">{shop.description}</p>}
          <p>📍 {shop.floor.name}{hours && <> &nbsp; 🕙 {hours}</>}</p>
          <p className="contacts">
            {shop.phone && <a href={`tel:${shop.phone}`}>☎ {shop.phone}</a>}
            {shop.telegram && <a href={telegramUrl(shop.telegram)} target="_blank" rel="noopener noreferrer">Telegram</a>}
            {safeUrl(shop.instagram) && <a href={shop.instagram} target="_blank" rel="noopener noreferrer">Instagram</a>}
            {safeUrl(shop.website) && <a href={shop.website} target="_blank" rel="noopener noreferrer">{t('website')}</a>}
          </p>
          <div className="row">
            <Link className="btn" to={`/map?floor=${shop.floor.number}&shop=${shop.slug}`}>{t('seeOnMap')}</Link>
            <button type="button" className="btn btn-ghost" onClick={share}>{t(copied ? 'copied' : 'share')}</button>
          </div>
          {shop.promotions.map((p) => (
            <div key={p.id} className="notice notice-gold">
              <b>{t('promo')}{p.discount_percent ? ` · −${p.discount_percent}%` : ''}</b>
              <span>{p.title} · {t('until', { date: dateText(lang, p.ends_at) })}</span>
            </div>
          ))}
          {shop.instagram_posts.length > 0 && (
            <div className="shop-reels">
              <div className="shop-reels-head">
                <h2>{t('shopVideos')}</h2>
                {shop.instagram_posts.length > BESIDE && <a href="#shop-videos">{t('all')} →</a>}
              </div>
              <ReelStrip posts={shop.instagram_posts.slice(0, BESIDE)} />
            </div>
          )}
        </div>
      </div>

      <section>
        <SectionHead title={t('products')} />
        {shop.items.length === 0 && <Empty>{t('noProducts')}</Empty>}
        <div className="grid grid-4">
          {shop.items.map((item) => (
            <article key={item.id} className="card item-card">
              <Link to={`/items/${item.id}`}>
                <Picture src={item.image} name={item.name} />
                <span className="item-name">{item.name}{item.kind === 'service' && <span className="badge">{t('service')}</span>}</span>
              </Link>
              <strong className="price">{priceText(t, item.price_type, item.price)}</strong>
              <div className="stack">{action(item)}</div>
            </article>
          ))}
        </div>
      </section>

      {shop.instagram_posts.length > BESIDE && (
        <section id="shop-videos"><SectionHead title={t('shopVideos')} /><InstagramGrid posts={shop.instagram_posts} /></section>
      )}
      {shop.videos.length > 0 && (
        <section><SectionHead title={t('videos')} /><VideoList videos={shop.videos} /></section>
      )}
      <Comments key={slug} path={`shops/${encodeURIComponent(slug)}/comments/`} rating={shop.rating} />
    </>
  )
}
