import { useState, type FormEvent, type InputHTMLAttributes, type ReactNode } from 'react'
import { ErrorBox } from './ui'

export function Field({ label, ...props }: { label: string } & InputHTMLAttributes<HTMLInputElement>) {
  return (
    <label className="field">
      <span>{label}</span>
      <input {...props} />
    </label>
  )
}

export const PhoneField = (props: { label: string; value: string; onChange: (v: string) => void }) => (
  <Field label={props.label} type="tel" required autoComplete="tel" placeholder="+998901234567" value={props.value}
    // People type spaces and brackets; the API wants digits only.
    onChange={(e) => props.onChange(e.target.value.replace(/[^\d+]/g, ''))} />
)

export const CodeField = (props: { label: string; value: string; onChange: (v: string) => void }) => (
  <Field label={props.label} required inputMode="numeric" autoComplete="one-time-code" pattern="\d{6}" maxLength={6} value={props.value}
    onChange={(e) => props.onChange(e.target.value.replace(/\D/g, ''))} />
)

// A form with a busy state and the server error under the button.
export function Form({ onSubmit, submit, children }: { onSubmit: () => Promise<unknown>; submit: string; children?: ReactNode }) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<unknown>(null)
  const send = async (event: FormEvent) => {
    event.preventDefault()
    setBusy(true)
    setError(null)
    try {
      await onSubmit()
    } catch (e) {
      setError(e)
    } finally {
      setBusy(false)
    }
  }
  return (
    <form className="form" onSubmit={send}>
      {children}
      <button type="submit" className="btn" disabled={busy}>{submit}</button>
      <ErrorBox error={error} />
    </form>
  )
}
