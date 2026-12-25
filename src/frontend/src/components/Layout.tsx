import { useEffect, useState, type FormEvent } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigate, useSearchParams } from 'react-router-dom'
import { api, type Lang, type Mall } from '../lib/api'
import { useAuth } from '../lib/auth'
import { useCart } from '../lib/cart'
import { hoursText, safeUrl } from '../lib/format'
import { LANGUAGES } from '../lib/i18n'
import { useLang } from '../lib/lang'
import { useAsync } from '../lib/useAsync'

export function Layout() {
  const { t, lang, setLang } = useLang()
  const { user } = useAuth()
  const { count } = useCart()
  const { pathname } = useLocation()
  const [params] = useSearchParams()
  const navigate = useNavigate()
  const q = params.get('q') ?? ''
  const [query, setQuery] = useState(q)
  const { data: mall } = useAsync(() => api<Mall>('mall/', { lang }), `mall|${lang}`)
  const name = mall?.name || t('siteName')

  useEffect(() => {
    setQuery(q)
  }, [q])
  useEffect(() => {
    // Braces matter: scrollTo returns a Promise in new browsers, and an effect must not return it.
    window.scrollTo(0, 0)
  }, [pathname])
  useEffect(() => {
    document.title = name
  }, [name])

  const search = (event: FormEvent) => {
    event.preventDefault()
    navigate(query.trim() ? `/shops?q=${encodeURIComponent(query.trim())}` : '/shops')
  }

  return (
    <>
      <header className="header">
        <div className="container header-top">
          <Link to="/" className="logo">{name}</Link>
          <form className="header-search" onSubmit={search} role="search">
            <input type="search" value={query} onChange={(e) => setQuery(e.target.value)} placeholder={t('searchPlaceholder')} aria-label={t('search')} />
          </form>
          <div className="header-actions">
            <select className="lang" value={lang} onChange={(e) => setLang(e.target.value as Lang)} aria-label={t('language')}>
              {LANGUAGES.map((l) => <option key={l.value} value={l.value}>{l.short}</option>)}
            </select>
            {user && <NavLink to="/orders" className="plain">{t('orders')}</NavLink>}
            <Link to="/cart" className="btn btn-ghost">{t('cart')}{count > 0 && ` · ${count}`}</Link>
            {user ? <Link to="/profile" className="btn">{t('profile')}</Link> : <Link to="/login" className="btn">{t('login')}</Link>}
          </div>
        </div>
        <nav className="container nav">
          <NavLink to="/" end>{t('home')}</NavLink>
          <NavLink to="/shops">{t('shops')}</NavLink>
          <NavLink to="/map">{t('map')}</NavLink>
          <NavLink to="/promotions">{t('promotions')}</NavLink>
        </nav>
      </header>
      <main className="container"><Outlet /></main>
      <footer className="footer">
        <div className="container footer-grid">
          <div>
            <p className="logo">{name}</p>
            <p>{mall?.address}</p>
          </div>
          {mall && hoursText(mall.opens_at, mall.closes_at) && (
            <div><h4>{t('hours')}</h4><p>{hoursText(mall.opens_at, mall.closes_at)}</p></div>
          )}
          {mall?.phone && <div><h4>{t('contact')}</h4><p><a href={`tel:${mall.phone}`}>{mall.phone}</a></p></div>}
          {(safeUrl(mall?.instagram) || safeUrl(mall?.website)) && (
            <div>
              <h4>{t('follow')}</h4>
              {safeUrl(mall?.instagram) && <p><a href={mall!.instagram} target="_blank" rel="noopener noreferrer">Instagram</a></p>}
              {safeUrl(mall?.website) && <p><a href={mall!.website} target="_blank" rel="noopener noreferrer">{t('website')}</a></p>}
            </div>
          )}
        </div>
      </footer>
    </>
  )
}
