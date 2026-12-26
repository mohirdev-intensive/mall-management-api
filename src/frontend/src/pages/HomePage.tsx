import { Link } from 'react-router-dom'
import { api, type Category, type InstagramPost, type Mall, type News, type Paginated, type Promotion, type Shop } from '../lib/api'
import { dateText, safeUrl } from '../lib/format'
import { useLang } from '../lib/lang'
import { useAsync } from '../lib/useAsync'
import { PromoCard, ShopCard, ShopRow } from '../components/cards'
import { Carousel } from '../components/Carousel'
import { Comments } from '../components/Comments'
import { InstagramGrid, VideoList } from '../components/media'
import { ErrorBox, Loading, SectionHead } from '../components/ui'

export function HomePage() {
  const { lang, t } = useLang()
  const promos = useAsync(() => api<Paginated<Promotion>>('promotions/', { lang }), `promos|${lang}`)
  const shops = useAsync(() => api<Paginated<Shop>>('shops/', { lang }), `shops|${lang}`)
  // The mall's chosen shops. With none chosen, the first shops are shown under a plain heading.
  const chosen = useAsync(() => api<Paginated<Shop>>('shops/?featured=true', { lang }), `featured|${lang}`)
  const categories = useAsync(() => api<Category[]>('categories/', { lang }), `categories|${lang}`)
  const posts = useAsync(() => api<InstagramPost[]>('instagram/?scope=all', { lang }), `posts|${lang}`)
  const news = useAsync(() => api<Paginated<News>>('news/', { lang }), `news|${lang}`)
  const mall = useAsync(() => api<Mall>('mall/', { lang }), `home-mall|${lang}`)

  const hero = promos.data?.results.find((p) => p.banner) ?? promos.data?.results[0]
  const heroImage = hero?.banner ?? mall.data?.photos[0]
  const shopList = shops.data?.results ?? []
  const featured = chosen.data?.results ?? []
  // Nothing is drawn while the choice is loading, so the cards do not change under the visitor.
  const cards = chosen.loading ? [] : featured.length ? featured : shopList

  return (
    <>
      <div className="hero-grid">
        <section className="hero">
          {heroImage && <img src={heroImage} alt="" />}
          <div className="hero-text">
            {hero ? (
              <>
                <span className="eyebrow">{t('promo')} · {hero.shop.name}</span>
                <h1>{hero.title}</h1>
                <Link className="btn btn-light" to={`/shops/${hero.shop.slug}`}>{t('seePromo')}</Link>
              </>
            ) : (
              <>
                <span className="eyebrow">{mall.data?.name}</span>
                <h1>{t('welcome')}</h1>
                <Link className="btn btn-light" to="/shops">{t('toShops')}</Link>
              </>
            )}
          </div>
        </section>
        <aside className="hero-side">
          <h2>{t('whereToday')}</h2>
          {shops.loading && <Loading />}
          {shopList.slice(0, 3).map((shop) => <ShopRow key={shop.id} shop={shop} />)}
          <Link className="btn btn-ghost" to="/map">{t('seeOnMap')}</Link>
        </aside>
      </div>

      <div className="chips">
        <Link to="/shops" className="chip active">{t('allCategories')}</Link>
        {categories.data?.map((c) => <Link key={c.id} to={`/shops?category=${c.slug}`} className="chip">{c.name}</Link>)}
      </div>

      <ErrorBox error={shops.error} onRetry={shops.reload} />
      {cards.length > 0 && (
        <section>
          <SectionHead title={t(featured.length ? 'featured' : 'shops')}><Link to="/shops">{t('all')} →</Link></SectionHead>
          <div className="grid grid-4">{cards.slice(0, 4).map((shop) => <ShopCard key={shop.id} shop={shop} />)}</div>
        </section>
      )}

      <ErrorBox error={promos.error} onRetry={promos.reload} />
      {Boolean(promos.data?.results.length) && (
        <section>
          <SectionHead title={t('promotions')}><Link to="/promotions">{t('all')} →</Link></SectionHead>
          <div className="grid grid-3">{promos.data!.results.slice(0, 3).map((p) => <PromoCard key={p.id} promo={p} />)}</div>
        </section>
      )}

      {Boolean(posts.data?.length) && (
        <section className="videos-band">
          <SectionHead title={t('videosTitle')}>
            {safeUrl(mall.data?.instagram) && <a href={mall.data!.instagram} target="_blank" rel="noopener noreferrer">Instagram →</a>}
          </SectionHead>
          <p className="meta">{t('videosNote')}</p>
          <InstagramGrid posts={posts.data!} />
        </section>
      )}

      {Boolean(news.data?.results.length) && (
        <section>
          <SectionHead title={t('news')} />
          <div className="grid grid-3">
            {news.data!.results.slice(0, 3).map((n) => (
              <article key={n.id} className="card news-card">
                {n.image && <img className="picture" src={n.image} alt="" loading="lazy" />}
                <time className="meta">{dateText(lang, n.published_at)}</time>
                <h3>{n.title}</h3>
                <p>{n.text}</p>
              </article>
            ))}
          </div>
        </section>
      )}

      {Boolean(mall.data?.videos.length) && (
        <section><SectionHead title={t('videos')} /><VideoList videos={mall.data!.videos} /></section>
      )}
      {Boolean(mall.data?.photos.length) && (
        <section>
          <SectionHead title={t('aboutMall')} />
          <Carousel>{mall.data!.photos.map((src) => <img key={src} className="picture" src={src} alt="" loading="lazy" />)}</Carousel>
        </section>
      )}
      {mall.data && <Comments path="mall/comments/" rating={mall.data.rating} />}
    </>
  )
}
