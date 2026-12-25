import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { api, type Floor, type Paginated, type Shop } from '../lib/api'
import { useLang } from '../lib/lang'
import { useAsync } from '../lib/useAsync'
import { ShopMeta } from '../components/cards'
import { FloorMap } from '../components/FloorMap'
import { Empty, ErrorBox, Loading, Picture } from '../components/ui'

// The list is paginated by 20, so all pages of the floor are read.
async function allShops(floor: number, lang: Parameters<typeof api>[1]) {
  const shops: Shop[] = []
  for (let page = 1; ; page++) {
    const data = await api<Paginated<Shop>>(`shops/?floor=${floor}&page=${page}`, lang)
    shops.push(...data.results)
    if (!data.next) return shops
  }
}

const NO_SHOPS: Shop[] = []

export function MapPage() {
  const { lang, t } = useLang()
  const [params, setParams] = useSearchParams()
  const [filter, setFilter] = useState('')
  const floors = useAsync(() => api<Floor[]>('floors/', { lang }), `floors|${lang}`)
  const requested = params.get('floor')
  const floor = floors.data?.find((f) => String(f.number) === requested) ?? floors.data?.[0]
  const shops = useAsync(
    () => (floor ? allShops(floor.number, { lang }) : Promise.resolve(NO_SHOPS)),
    `floor|${floor?.number}|${lang}`,
  )
  const selected = params.get('shop')
  const current = shops.data?.find((s) => s.slug === selected)

  const select = (slug: string) => setParams({ floor: String(floor!.number), shop: slug }, { replace: true })

  if (floors.loading && !floors.data) return <Loading />
  if (floors.error) return <ErrorBox error={floors.error} onRetry={floors.reload} />
  if (!floor) return <Empty>{t('noFloors')}</Empty>

  const visible = (shops.data ?? NO_SHOPS).filter((s) => s.name.toLowerCase().includes(filter.trim().toLowerCase()))

  return (
    <>
      <h1>{t('floorsMap')}</h1>
      <div className="chips">
        {floors.data!.map((f) => (
          <button type="button" key={f.id} className={`chip ${f.id === floor.id ? 'active' : ''}`} onClick={() => setParams({ floor: String(f.number) })}>{f.name}</button>
        ))}
      </div>
      {floor.description && <p className="meta">{floor.description}</p>}
      <div className="map-layout">
        <aside>
          <input type="search" value={filter} onChange={(e) => setFilter(e.target.value)} placeholder={t('shopName')} aria-label={t('search')} />
          {current && <Link className="btn" to={`/shops/${current.slug}`}>{t('goToShop')}: {current.name}</Link>}
          {shops.loading && <Loading />}
          <ErrorBox error={shops.error} onRetry={shops.reload} />
          {shops.data?.length === 0 && <Empty>{t('noShopsOnFloor')}</Empty>}
          <div className="map-list">
            {visible.map((shop) => (
              <button type="button" key={shop.id} className={`card shop-row ${shop.slug === selected ? 'active' : ''}`} onClick={() => select(shop.slug)} aria-pressed={shop.slug === selected}>
                <Picture src={shop.photo} name={shop.name} />
                <span><strong>{shop.name}</strong><ShopMeta shop={shop} /></span>
              </button>
            ))}
          </div>
        </aside>
        <div className="card map-box">
          {floor.map_svg ? (
            <FloorMap svgUrl={floor.map_svg} shops={shops.data ?? NO_SHOPS} selected={selected} onSelect={select} />
          ) : (
            <Empty>{t('noMap')}</Empty>
          )}
        </div>
      </div>
      {floor.photos.length > 0 && (
        <div className="grid grid-3 floor-photos">
          {floor.photos.map((p) => <img key={p.id} className="picture" src={p.image} alt={floor.name} loading="lazy" />)}
        </div>
      )}
    </>
  )
}
