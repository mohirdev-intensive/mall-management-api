import { Link, useParams } from 'react-router-dom'
import { api, type ItemDetail } from '../lib/api'
import { priceText } from '../lib/format'
import { useLang } from '../lib/lang'
import { useAsync } from '../lib/useAsync'
import { AddToCart } from '../components/AddToCart'
import { Comments } from '../components/Comments'
import { VideoList } from '../components/media'
import { ErrorBox, Loading, Picture, SectionHead } from '../components/ui'

export function ItemPage() {
  const { id = '' } = useParams()
  const { lang, t } = useLang()
  const { data: item, error, loading, reload } = useAsync(() => api<ItemDetail>(`items/${encodeURIComponent(id)}/`, { lang }), `${id}|${lang}`)

  if (loading && !item) return <Loading />
  if (!item) return <ErrorBox error={error} onRetry={reload} />

  return (
    <>
      <p className="crumbs"><Link to="/shops">{t('shops')}</Link> / <Link to={`/shops/${item.shop.slug}`}>{item.shop.name}</Link> / {item.name}</p>
      <div className="shop-top">
        <Picture src={item.image} name={item.name} className="shop-photo" />
        <div className="shop-info">
          <h1>{item.name}</h1>
          {item.kind === 'service' && <span className="badge">{t('service')}</span>}
          <p className="price big">{priceText(t, item.price_type, item.price)}</p>
          <div className="row"><AddToCart item={item} /></div>
          <p><Link to={`/shops/${item.shop.slug}`}>{item.shop.name} →</Link></p>
        </div>
      </div>
      {item.videos.length > 0 && <section><SectionHead title={t('videos')} /><VideoList videos={item.videos} /></section>}
      <Comments key={id} path={`items/${encodeURIComponent(id)}/comments/`} rating={item.rating} />
    </>
  )
}
