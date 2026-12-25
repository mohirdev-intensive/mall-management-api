import { useSearchParams } from 'react-router-dom'
import { api, type Category, type Floor, type Paginated, type Shop } from '../lib/api'
import { useLang } from '../lib/lang'
import { useAsync } from '../lib/useAsync'
import { ShopCard } from '../components/cards'
import { Empty, ErrorBox, Loading, Pagination } from '../components/ui'

export function ShopsPage() {
  const { lang, t } = useLang()
  const [params, setParams] = useSearchParams()
  const page = Number(params.get('page')) || 1

  const query = new URLSearchParams()
  for (const key of ['q', 'category', 'floor', 'page', 'lang_only']) {
    const value = params.get(key)
    if (value) query.set(key, value)
  }
  const shops = useAsync(() => api<Paginated<Shop>>(`shops/?${query}`, { lang }), `${query}|${lang}`)
  const categories = useAsync(() => api<Category[]>('categories/', { lang }), `categories|${lang}`)
  const floors = useAsync(() => api<Floor[]>('floors/', { lang }), `floors|${lang}`)

  const update = (key: string, value: string) => {
    const next = new URLSearchParams(params)
    if (value) next.set(key, value)
    else next.delete(key)
    if (key !== 'page') next.delete('page')
    setParams(next)
  }
  const category = params.get('category') ?? ''
  const q = params.get('q')

  return (
    <>
      <h1>{t('shops')}{q ? `: “${q}”` : ''}</h1>
      <div className="chips">
        <button type="button" className={`chip ${category ? '' : 'active'}`} onClick={() => update('category', '')}>{t('allCategories')}</button>
        {categories.data?.map((c) => (
          <button type="button" key={c.id} className={`chip ${category === c.slug ? 'active' : ''}`} onClick={() => update('category', c.slug)}>{c.name}</button>
        ))}
      </div>
      <div className="filters">
        <select value={params.get('floor') ?? ''} onChange={(e) => update('floor', e.target.value)} aria-label={t('floor')}>
          <option value="">{t('allFloors')}</option>
          {floors.data?.map((f) => <option key={f.id} value={f.number}>{f.name}</option>)}
        </select>
        {q && (
          <label className="check">
            <input type="checkbox" checked={params.get('lang_only') === 'true'} onChange={(e) => update('lang_only', e.target.checked ? 'true' : '')} />
            {t('onlyThisLanguage')}
          </label>
        )}
      </div>
      {shops.loading && <Loading />}
      <ErrorBox error={shops.error} onRetry={shops.reload} />
      {shops.data?.results.length === 0 && <Empty>{t('noResults')}</Empty>}
      <div className="grid grid-4">{shops.data?.results.map((shop) => <ShopCard key={shop.id} shop={shop} />)}</div>
      {shops.data && <Pagination page={page} count={shops.data.count} onPage={(n) => update('page', String(n))} />}
    </>
  )
}
