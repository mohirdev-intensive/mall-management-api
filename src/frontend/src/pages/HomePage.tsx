import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { getJson, type InstagramPost, type Mall, type Paginated, type Promotion } from '../lib/api'
import { useLang } from '../lib/LanguageContext'
import { shortTime } from '../lib/format'
import { useAsync } from '../lib/useAsync'

export function HomePage() {
  const { lang, t } = useLang()
  const navigate = useNavigate()
  const [query, setQuery] = useState('')

  const mall = useAsync(() => getJson<Mall>('/mall/', { lang }), [lang])
  const promotions = useAsync(
    () => getJson<Paginated<Promotion>>('/promotions/', { lang, pinned: 'true' }),
    [lang],
  )
  const posts = useAsync(() => getJson<InstagramPost[]>('/instagram/'), [])

  const submit = (event: FormEvent) => {
    event.preventDefault()
    navigate(`/catalog?q=${encodeURIComponent(query)}&lang=${lang}`)
  }

  return (
    <>
      <section className="hero">
        <h1>{mall.data?.name ?? t('siteName')}</h1>
        {mall.data && (
          <p className="muted">
            {mall.data.address}
            {mall.data.opens_at && mall.data.closes_at &&
              ` · ${shortTime(mall.data.opens_at)}–${shortTime(mall.data.closes_at)}`}
          </p>
        )}
        <form className="search" onSubmit={submit} role="search">
          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder={t('search')}
            aria-label={t('search')}
          />
          <button type="submit">{t('searchButton')}</button>
        </form>
      </section>

      {promotions.data && promotions.data.results.length > 0 && (
        <section>
          <h2>{t('promotions')}</h2>
          <ul className="promo-list">
            {promotions.data.results.map((promo) => (
              <li key={promo.id} className="promo">
                {promo.banner && <img src={promo.banner} alt="" loading="lazy" />}
                <div>
                  <strong>{promo.title}</strong>
                  {promo.discount_percent && <span> −{promo.discount_percent}%</span>}
                  <div className="muted">
                    <Link to={`/shops/${promo.shop.slug}`}>{promo.shop.name}</Link>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        </section>
      )}

      {posts.data && posts.data.length > 0 && (
        <section>
          <h2>{t('mallPosts')}</h2>
          <ul className="post-list">
            {posts.data.map((post) => (
              <li key={post.id}>
                <a href={post.url} target="_blank" rel="noopener noreferrer">
                  {post.kind === 'video' ? t('video') : t('post')}
                </a>
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  )
}
