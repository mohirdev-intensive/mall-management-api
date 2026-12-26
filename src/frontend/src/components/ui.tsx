import type { ReactNode } from 'react'
import { useLang } from '../lib/lang'

export function Loading() {
  const { t } = useLang()
  return <p className="state" role="status">{t('loading')}</p>
}

export function ErrorBox({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const { t, errorText } = useLang()
  if (!error) return null
  return (
    <div className="notice notice-error" role="alert">
      <span>{errorText(error)}</span>
      {onRetry && <button type="button" className="btn btn-ghost btn-small" onClick={onRetry}>{t('retry')}</button>}
    </div>
  )
}

export function Empty({ children }: { children: ReactNode }) {
  return <p className="state">{children}</p>
}

export function SectionHead({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="section-head">
      <h2>{title}</h2>
      {children}
    </div>
  )
}

// A picture from the API, or a calm placeholder with the first letter.
export function Picture({ src, name, className = '' }: { src?: string | null; name: string; className?: string }) {
  if (src) return <img className={`picture ${className}`} src={src} alt={name} loading="lazy" />
  return <span className={`picture placeholder ${className}`} aria-hidden="true">{name.trim().charAt(0)}</span>
}

export function Pagination({ page, count, onPage }: { page: number; count: number; onPage: (page: number) => void }) {
  const { t } = useLang()
  const pages = Math.ceil(count / 20)
  if (pages <= 1) return null
  return (
    <nav className="pagination">
      <button type="button" className="btn btn-ghost" disabled={page <= 1} onClick={() => onPage(page - 1)}>← {t('prev')}</button>
      <span>{page} / {pages}</span>
      <button type="button" className="btn btn-ghost" disabled={page >= pages} onClick={() => onPage(page + 1)}>{t('next')} →</button>
    </nav>
  )
}
