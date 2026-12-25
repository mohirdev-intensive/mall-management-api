import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { api, type Comment, type Paginated, type Rating } from '../lib/api'
import { useAuth } from '../lib/auth'
import { dateText } from '../lib/format'
import { useLang } from '../lib/lang'
import { useAsync } from '../lib/useAsync'
import { Empty, ErrorBox, Loading, Pagination } from './ui'

export const Stars = ({ value }: { value: number }) => (
  <span className="stars" aria-label={`${value} / 5`}>{'★'.repeat(Math.round(value))}{'☆'.repeat(5 - Math.round(value))}</span>
)

function CommentForm({ initial, submit, onCancel }: {
  initial?: Comment
  submit: (body: { text: string; rating?: number }) => Promise<void>
  onCancel?: () => void
}) {
  const { t } = useLang()
  const [text, setText] = useState(initial?.text ?? '')
  const [rating, setRating] = useState(initial?.rating ? String(initial.rating) : '')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<unknown>(null)

  const send = async (event: FormEvent) => {
    event.preventDefault()
    setBusy(true)
    setError(null)
    try {
      await submit({ text: text.trim(), ...(rating ? { rating: Number(rating) } : {}) })
      if (!initial) {
        setText('')
        setRating('')
      }
    } catch (e) {
      setError(e)
    } finally {
      setBusy(false)
    }
  }

  return (
    <form className="comment-form" onSubmit={send}>
      <textarea required maxLength={1000} rows={3} value={text} onChange={(e) => setText(e.target.value)} placeholder={t('writeReview')} aria-label={t('writeReview')} />
      <div className="row">
        <select value={rating} onChange={(e) => setRating(e.target.value)} aria-label={t('stars')}>
          <option value="">{t('stars')}</option>
          {[5, 4, 3, 2, 1].map((n) => <option key={n} value={n}>{'★'.repeat(n)}</option>)}
        </select>
        <button type="submit" className="btn" disabled={busy || !text.trim()}>{t(initial ? 'save' : 'send')}</button>
        {onCancel && <button type="button" className="btn btn-ghost" onClick={onCancel}>{t('cancel')}</button>}
      </div>
      <ErrorBox error={error} />
    </form>
  )
}

// `path` is mall/comments/, shops/{slug}/comments/ or items/{id}/comments/.
export function Comments({ path, rating }: { path: string; rating?: Rating }) {
  const { t, lang } = useLang()
  const { user, ready } = useAuth()
  const [page, setPage] = useState(1)
  const [editing, setEditing] = useState<string | null>(null)
  const [actionError, setActionError] = useState<unknown>(null)
  const { data, error, loading, reload } = useAsync(
    () => (ready ? api<Paginated<Comment>>(`${path}?page=${page}`, { lang }) : new Promise<Paginated<Comment>>(() => {})),
    `${path}|${page}|${lang}|${ready}|${user?.id}`,
  )

  const remove = async (id: string) => {
    setActionError(null)
    try {
      await api(`comments/${id}/`, { method: 'DELETE' })
      if (data?.results.length === 1 && page > 1) setPage(page - 1)
      else reload()
    } catch (e) {
      setActionError(e)
    }
  }

  return (
    <section className="comments">
      <h2>
        {t('reviews')}
        {rating?.average != null && <small> <Stars value={rating.average} /> {rating.average} ({rating.count})</small>}
      </h2>
      {user?.can_buy ? (
        <CommentForm
          submit={async (body) => {
            await api(path, { method: 'POST', body })
            setPage(1)
            reload()
          }}
        />
      ) : (
        <p className="notice">
          {t('loginToReview')} <Link to={user ? '/verify' : '/login'}>{t(user ? 'verifyTitle' : 'login')} →</Link>
        </p>
      )}
      <ErrorBox error={actionError} />
      {loading && <Loading />}
      <ErrorBox error={error} onRetry={reload} />
      {data?.results.length === 0 && <Empty>{t('noReviews')}</Empty>}
      <ul>
        {data?.results.map((comment) => (
          <li key={comment.id} className="card">
            {editing === comment.id ? (
              <CommentForm
                initial={comment}
                onCancel={() => setEditing(null)}
                submit={async (body) => {
                  await api(`comments/${comment.id}/`, { method: 'PATCH', body })
                  setEditing(null)
                  reload()
                }}
              />
            ) : (
              <>
                <header>
                  <strong>{comment.author || t('anonymous')}</strong>
                  {comment.is_buyer && <span className="badge">{t('buyer')}</span>}
                  {comment.rating && <Stars value={comment.rating} />}
                  <time className="meta">{dateText(lang, comment.created_at)}</time>
                </header>
                {/* React escapes text, so a comment can never run as HTML. */}
                <p>{comment.text}</p>
                {comment.reply && <p className="reply"><b>{t('shopReply')}:</b> {comment.reply}</p>}
                {comment.is_mine && (
                  <div className="row">
                    <button type="button" className="link" onClick={() => setEditing(comment.id)}>{t('edit')}</button>
                    <button type="button" className="link danger" onClick={() => remove(comment.id)}>{t('remove')}</button>
                  </div>
                )}
              </>
            )}
          </li>
        ))}
      </ul>
      {data && <Pagination page={page} count={data.count} onPage={setPage} />}
    </section>
  )
}
