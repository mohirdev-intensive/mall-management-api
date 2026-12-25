import { useState } from 'react'
import { Link, Navigate, useLocation, useNavigate, useSearchParams } from 'react-router-dom'
import { api, type User } from '../lib/api'
import { useAuth } from '../lib/auth'
import { useLang } from '../lib/lang'
import { CodeField, Field, Form, PhoneField } from '../components/Form'
import { Loading } from '../components/ui'

// Where to go back after login. Only a path inside this site is accepted.
function useReturnPath() {
  const from = (useLocation().state as { from?: string } | null)?.from
  return from?.startsWith('/') && !from.startsWith('//') ? from : '/'
}

export function LoginPage() {
  const { t } = useLang()
  const { user, login } = useAuth()
  const back = useReturnPath()
  const [phone, setPhone] = useState('+998')
  const [password, setPassword] = useState('')
  if (user) return <Navigate to={back} replace />
  return (
    <div className="auth card">
      <h1>{t('login')}</h1>
      <Form submit={t('login')} onSubmit={() => login(phone, password)}>
        <PhoneField label={t('phone')} value={phone} onChange={setPhone} />
        <Field label={t('password')} type="password" required autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} />
      </Form>
      <p><Link to="/reset">{t('forgot')}</Link></p>
      <p>{t('noAccount')} <Link to="/register" state={{ from: back }}>{t('register')}</Link></p>
    </div>
  )
}

export function RegisterPage() {
  const { t } = useLang()
  const { user, register } = useAuth()
  const back = useReturnPath()
  const [form, setForm] = useState({ phone: '+998', password: '', email: '', name: '' })
  const set = (key: keyof typeof form) => (value: string) => setForm((old) => ({ ...old, [key]: value }))
  // A new account is not verified yet, so the next step is verification.
  if (user) return <Navigate to="/verify" state={{ from: back }} replace />
  return (
    <div className="auth card">
      <h1>{t('register')}</h1>
      <Form submit={t('register')} onSubmit={() => register({ phone: form.phone, password: form.password, ...(form.email && { email: form.email }), ...(form.name && { name: form.name }) })}>
        <PhoneField label={t('phone')} value={form.phone} onChange={set('phone')} />
        <Field label={`${t('password')} (${t('passwordHint')})`} type="password" required minLength={8} autoComplete="new-password" value={form.password} onChange={(e) => set('password')(e.target.value)} />
        <Field label={t('emailOptional')} type="email" autoComplete="email" value={form.email} onChange={(e) => set('email')(e.target.value)} />
        <Field label={t('nameOptional')} maxLength={50} autoComplete="name" value={form.name} onChange={(e) => set('name')(e.target.value)} />
      </Form>
      <p>{t('haveAccount')} <Link to="/login" state={{ from: back }}>{t('login')}</Link></p>
    </div>
  )
}

export function VerifyPage() {
  const { t } = useLang()
  const { user, ready, setUser, reloadUser } = useAuth()
  const back = useReturnPath()
  const navigate = useNavigate()
  const [bot, setBot] = useState<string | null>(null)
  const [code, setCode] = useState('')
  const [sent, setSent] = useState(false)

  if (!ready) return <Loading />
  if (!user) return <Navigate to="/login" state={{ from: '/verify' }} replace />

  if (user.can_buy && user.phone_verified) {
    return (
      <div className="auth card">
        <p className="notice notice-ok">{t('verified')}</p>
        <button type="button" className="btn" onClick={() => navigate(back)}>OK</button>
      </div>
    )
  }

  return (
    <div className="auth card">
      <h1>{t('verifyTitle')}</h1>
      <p>{t('verifyWhy')}</p>
      {user.can_buy && <p className="notice notice-ok">{t('verified')} <Link to={back}>OK →</Link></p>}

      <h2>{t('byTelegram')}</h2>
      {!bot ? (
        <Form submit={t('byTelegram')} onSubmit={async () => setBot((await api<{ url: string }>('auth/telegram/link/', { method: 'POST' })).url)} />
      ) : (
        <>
          <p>{t('botSteps')}</p>
          {bot.startsWith('https://') && <a className="btn btn-ghost" href={bot} target="_blank" rel="noopener noreferrer">{t('openBot')} ↗</a>}
          <Form submit={t('confirm')} onSubmit={async () => {
            await api('auth/telegram/verify/', { method: 'POST', body: { code } })
            await reloadUser()
          }}>
            <CodeField label={t('code')} value={code} onChange={setCode} />
          </Form>
        </>
      )}

      {!user.can_buy && (
        <>
          <h2>{t('byEmail')}</h2>
          {!user.email ? (
            <p className="meta">{t('noEmail')}</p>
          ) : sent ? (
            <>
              <p className="notice notice-ok">{t('letterSent')}</p>
              <Form submit={t('iVerified')} onSubmit={async () => setUser(await api<User>('auth/me/'))} />
            </>
          ) : (
            <Form submit={t('sendLetter')} onSubmit={async () => {
              await api('auth/email/verify/request/', { method: 'POST' })
              setSent(true)
            }}>
              <p className="meta">{user.email}</p>
            </Form>
          )}
        </>
      )}
    </div>
  )
}

// The link from the email only opens this page: confirming needs a button press.
export function VerifyEmailPage() {
  const { t } = useLang()
  const { user, reloadUser } = useAuth()
  const [params] = useSearchParams()
  const uid = params.get('uid')
  const token = params.get('token')
  const [done, setDone] = useState(false)
  return (
    <div className="auth card">
      <h1>{t('confirmEmail')}</h1>
      {!uid || !token ? (
        <p className="notice notice-error">{t('badLink')}</p>
      ) : done ? (
        <p className="notice notice-ok">{t('verified')} <Link to={user ? '/' : '/login'}>OK →</Link></p>
      ) : (
        <Form submit={t('confirmEmail')} onSubmit={async () => {
          await api('auth/email/verify/confirm/', { method: 'POST', body: { uid, token } })
          if (user) await reloadUser()
          setDone(true)
        }} />
      )}
    </div>
  )
}

export function ResetPage() {
  const { t } = useLang()
  const [way, setWay] = useState<'telegram' | 'email'>('telegram')
  const [phone, setPhone] = useState('+998')
  const [email, setEmail] = useState('')
  const [code, setCode] = useState('')
  const [password, setPassword] = useState('')
  const [step, setStep] = useState<'ask' | 'sent' | 'done'>('ask')
  const choose = (next: typeof way) => {
    setWay(next)
    setStep('ask')
  }

  return (
    <div className="auth card">
      <h1>{t('resetTitle')}</h1>
      <div className="chips">
        <button type="button" className={`chip ${way === 'telegram' ? 'active' : ''}`} onClick={() => choose('telegram')}>{t('byTelegram')}</button>
        <button type="button" className={`chip ${way === 'email' ? 'active' : ''}`} onClick={() => choose('email')}>{t('byEmail')}</button>
      </div>
      {step === 'done' && <p className="notice notice-ok">{t('passwordChanged')} <Link to="/login">{t('login')} →</Link></p>}
      {step === 'ask' && way === 'telegram' && (
        <Form key="ask-phone" submit={t('getCode')} onSubmit={async () => {
          await api('auth/password/reset/telegram/', { method: 'POST', body: { phone } })
          setStep('sent')
        }}>
          <PhoneField label={t('phone')} value={phone} onChange={setPhone} />
        </Form>
      )}
      {step === 'ask' && way === 'email' && (
        <Form key="ask-email" submit={t('sendLetter')} onSubmit={async () => {
          await api('auth/password/reset/', { method: 'POST', body: { email } })
          setStep('sent')
        }}>
          <Field label={t('email')} type="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
        </Form>
      )}
      {step === 'sent' && way === 'email' && <p className="notice notice-ok">{t('resetSentEmail')}</p>}
      {step === 'sent' && way === 'telegram' && (
        <>
          <p className="notice notice-ok">{t('resetSentPhone')}</p>
          <Form key="confirm" submit={t('save')} onSubmit={async () => {
            await api('auth/password/reset/telegram/confirm/', { method: 'POST', body: { phone, code, password } })
            setStep('done')
          }}>
            <CodeField label={t('code')} value={code} onChange={setCode} />
            <Field label={t('newPassword')} type="password" required minLength={8} autoComplete="new-password" value={password} onChange={(e) => setPassword(e.target.value)} />
          </Form>
        </>
      )}
      <p><Link to="/login">← {t('login')}</Link></p>
    </div>
  )
}

export function ResetPasswordPage() {
  const { t } = useLang()
  const [params] = useSearchParams()
  const uid = params.get('uid')
  const token = params.get('token')
  const [password, setPassword] = useState('')
  const [done, setDone] = useState(false)
  return (
    <div className="auth card">
      <h1>{t('newPassword')}</h1>
      {!uid || !token ? (
        <p className="notice notice-error">{t('badLink')}</p>
      ) : done ? (
        <p className="notice notice-ok">{t('passwordChanged')} <Link to="/login">{t('login')} →</Link></p>
      ) : (
        <Form submit={t('save')} onSubmit={async () => {
          await api('auth/password/reset/confirm/', { method: 'POST', body: { uid, token, password } })
          setDone(true)
        }}>
          <Field label={`${t('newPassword')} (${t('passwordHint')})`} type="password" required minLength={8} autoComplete="new-password" value={password} onChange={(e) => setPassword(e.target.value)} />
        </Form>
      )}
    </div>
  )
}

export function ProfilePage() {
  const { t } = useLang()
  const { user, setUser, logout } = useAuth()
  const navigate = useNavigate()
  const [name, setName] = useState(user?.name ?? '')
  const [saved, setSaved] = useState(false)
  if (!user) return null
  return (
    <div className="auth card">
      <h1>{t('profile')}</h1>
      <p>{user.phone}{user.email && <><br />{user.email}</>}</p>
      {user.can_buy ? <p className="notice notice-ok">{t('verified')}</p> : null}
      {(!user.can_buy || !user.telegram_linked) && <p><Link to="/verify">{t('verifyTitle')} →</Link></p>}
      <Form submit={t(saved ? 'saved' : 'save')} onSubmit={async () => {
        setUser(await api<User>('auth/me/', { method: 'PATCH', body: { name } }))
        setSaved(true)
      }}>
        <Field label={t('name')} maxLength={50} value={name} onChange={(e) => { setName(e.target.value); setSaved(false) }} />
      </Form>
      <p><Link to="/orders">{t('orders')} →</Link></p>
      <Form submit={t('logout')} onSubmit={async () => {
        await logout()
        navigate('/')
      }} />
    </div>
  )
}
