import { useState } from 'react'
import { api, type Paginated, type Promotion } from '../lib/api'
import { useLang } from '../lib/lang'
import { useAsync } from '../lib/useAsync'
import { PromoCard } from '../components/cards'
import { Empty, ErrorBox, Loading, Pagination } from '../components/ui'

export function PromotionsPage() {
  const { lang, t } = useLang()
  const [page, setPage] = useState(1)
  const { data, error, loading, reload } = useAsync(() => api<Paginated<Promotion>>(`promotions/?page=${page}`, { lang }), `${page}|${lang}`)
  return (
    <>
      <h1>{t('promotions')}</h1>
      {loading && <Loading />}
      <ErrorBox error={error} onRetry={reload} />
      {data?.results.length === 0 && <Empty>{t('noResults')}</Empty>}
      <div className="grid grid-3">{data?.results.map((p) => <PromoCard key={p.id} promo={p} />)}</div>
      {data && <Pagination page={page} count={data.count} onPage={setPage} />}
    </>
  )
}
