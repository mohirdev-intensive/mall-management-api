import { createContext, useContext, useState, type ReactNode } from 'react'
import type { Lang } from './api'
import { tr, type TextKey } from './i18n'

const STORAGE_KEY = 'site-lang'
const DEFAULT_LANG: Lang = 'uz-lat'

type LangContextValue = { lang: Lang; setLang: (lang: Lang) => void; t: (key: TextKey) => string }

const LangContext = createContext<LangContextValue | null>(null)

function readStoredLang(): Lang {
  const stored = typeof localStorage === 'undefined' ? null : localStorage.getItem(STORAGE_KEY)
  return stored === 'uz-lat' || stored === 'uz-cyr' || stored === 'ru' || stored === 'en' ? stored : DEFAULT_LANG
}

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<Lang>(readStoredLang)

  const setLang = (next: Lang) => {
    localStorage.setItem(STORAGE_KEY, next)
    setLangState(next)
  }

  const value: LangContextValue = { lang, setLang, t: (key) => tr(key, lang) }
  return <LangContext.Provider value={value}>{children}</LangContext.Provider>
}

export function useLang(): LangContextValue {
  const value = useContext(LangContext)
  if (!value) throw new Error('useLang must be used inside LanguageProvider')
  return value
}
