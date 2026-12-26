import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from 'react'
import { useSearchParams } from 'react-router-dom'
import { ApiError, type Lang } from './api'
import { LANGUAGES, translate, translateServer, type Translate } from './i18n'

type LangValue = { lang: Lang; setLang: (lang: Lang) => void; t: Translate; errorText: (error: unknown) => string }

const LangContext = createContext<LangValue | null>(null)
const isLang = (value: string | null): value is Lang => LANGUAGES.some((l) => l.value === value)

export function LangProvider({ children }: { children: ReactNode }) {
  const [params, setParams] = useSearchParams()
  // Links from the bot and emails carry ?lang=. Otherwise the last choice is used.
  const fromUrl = params.get('lang')
  const [stored, setStored] = useState<Lang>(() => {
    const saved = localStorage.getItem('lang')
    return isLang(saved) ? saved : 'uz-lat'
  })
  const lang = isLang(fromUrl) ? fromUrl : stored

  useEffect(() => {
    localStorage.setItem('lang', lang)
    setStored(lang)
    document.documentElement.lang = lang === 'uz-lat' ? 'uz-Latn' : lang === 'uz-cyr' ? 'uz-Cyrl' : lang
  }, [lang])

  const setLang = (next: Lang) => {
    setStored(next)
    if (fromUrl) {
      const copy = new URLSearchParams(params)
      copy.delete('lang')
      setParams(copy, { replace: true })
    }
  }

  const t = useCallback<Translate>((key, vars) => translate(lang, key, vars), [lang])

  const errorText = useCallback(
    (error: unknown) => {
      if (error instanceof ApiError) {
        if (!error.errors.length) return t('error')
        // Two server messages can translate to the same sentence, so repeats are dropped.
        return [...new Set(error.errors.map((e) => translateServer(t, e.message, e.field)))].join(' ')
      }
      return error instanceof TypeError ? t('e_network') : t('error')
    },
    [t],
  )

  return <LangContext.Provider value={{ lang, setLang, t, errorText }}>{children}</LangContext.Provider>
}

export function useLang(): LangValue {
  const value = useContext(LangContext)
  if (!value) throw new Error('useLang must be used inside LangProvider')
  return value
}
