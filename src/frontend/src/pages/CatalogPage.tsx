import { useSearchParams } from 'react-router-dom'
import { getJson, type Category, type Floor, type Paginated, type ShopListItem } from '../lib/api'
import { useLang } from '../lib/LanguageContext'
import { useAsync } from '../lib/useAsync'
import { ShopCard } from '../components/ShopCard'

// The search and filters live in the URL (?q=...&category=...), so a link can be shared
// and the browser Back button works.
export function CatalogPage() {
  const { lang, t } = useLang()
  const [params, setParams] = useSearchParams()

  const q = params.get('q') ?? ''
  const category = params.get('category') ?? ''
  const floor = params.get('floor') ?? ''
  const onlyThisLanguage = params.get('lang_only') === 'true'
  const page = params.get('page') ?? '1'

  const categories = useAsync(() => getJson<Category[]>('/categories/', { lang }), [lang])
  const floors = useAsync(() => getJson<Floor[]>('/floors/', { lang }), [lang])
  const shops = useAsync(
    () =>
      getJson<Paginated<ShopListItem>>('/shops/', {
        q,
        lang,
        category,
        floor,
        lang_only: onlyThisLanguage ? 'true' : undefined,
        page,
      }),
    [q, lang, category, floor, onlyThisLanguage, page],
  )

  const update = (changes: Record<string, string | undefined>) => {
    const next = new URLSearchParams(params)
    for (const [key, value] of Object.entries(changes)) {
      if (value) next.set(key, value)
      else next.delete(key)
    }
    if (!('page' in changes)) next.delete('page') // a new search starts at page 1
    setParams(next)
  }

  const totalPages = shops.data ? Math.max(1, Math.ceil(shops.data.count / 20)) : 1

  return (
    <>
      <h1>{t('catalog')}</h1>

      <form className="filters" role="search" onSubmit={(event) => event.preventDefault()}>
        <input
          type="search"
          defaultValue={q}
          placeholder={t('search')}
          aria-label={t('search')}
          onKeyDown={(event) => {
            if (event.key === 'Enter') update({ q: (event.target as HTMLInputElement).value })
          }}
          onBlur={(event) => {
            if (event.target.value !== q) update({ q: event.target.value })
          }}
        />
        <label className="checkbox">
          <input
            type="checkbox"
            checked={onlyThisLanguage}
            onChange={(event) => update({ lang_only: event.target.checked ? 'true' : undefined })}
          />
          {t('onlyThisLanguage')}
        </label>

        <select aria-label={t('allCategories')} value={category} onChange={(e) => update({ category: e.target.value })}>
          <option value="">{t('allCategories')}</option>
          {categories.data?.map((c) => (
            <option key={c.id} value={c.slug}>{c.name}</option>
          ))}
        </select>

        <select aria-label={t('allFloors')} value={floor} onChange={(e) => update({ floor: e.target.value })}>
          <option value="">{t('allFloors')}</option>
          {floors.data?.map((f) => (
            <option key={f.id} value={f.number}>{t('floor')} {f.number} — {f.name}</option>
          ))}
        </select>
      </form>

      {shops.loading && <p>{t('loading')}</p>}
      {shops.error && <p role="alert">{t('error')}</p>}
      {shops.data && shops.data.results.length === 0 && <p>{t('noResults')}</p>}

      {shops.data && shops.data.results.length > 0 && (
        <div className="shop-grid">
          {shops.data.results.map((shop) => (
            <ShopCard key={shop.id} shop={shop} />
          ))}
        </div>
      )}

      {shops.data && totalPages > 1 && (
        <nav className="pager" aria-label="Pages">
          <button disabled={page === '1'} onClick={() => update({ page: String(Number(page) - 1) })}>‹</button>
          <span>{page} / {totalPages}</span>
          <button disabled={Number(page) >= totalPages} onClick={() => update({ page: String(Number(page) + 1) })}>›</button>
        </nav>
      )}
    </>
  )
}
