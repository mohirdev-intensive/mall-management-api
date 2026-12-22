import type { ReactNode } from 'react'
import { Link, NavLink } from 'react-router-dom'
import { LANGUAGES } from '../lib/i18n'
import { useLang } from '../lib/LanguageContext'

export function Layout({ children }: { children: ReactNode }) {
  const { lang, setLang, t } = useLang()

  return (
    <>
      <header className="site-header">
        <Link to="/" className="brand">{t('siteName')}</Link>
        <nav aria-label="Main">
          <NavLink to="/">{t('home')}</NavLink>
          <NavLink to="/catalog">{t('catalog')}</NavLink>
        </nav>
        <select
          aria-label="Language"
          value={lang}
          onChange={(event) => setLang(event.target.value as typeof lang)}
        >
          {LANGUAGES.map((option) => (
            <option key={option.value} value={option.value}>{option.label}</option>
          ))}
        </select>
      </header>
      <main className="page">{children}</main>
    </>
  )
}
