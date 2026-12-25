import type { Lang } from './api'
import type { Translate } from './i18n'

// "250 000 so‘m". Prices are whole sums.
export function money(t: Translate, value: number): string {
  return `${value.toLocaleString('ru-RU').replace(/\u00a0/g, ' ')} ${t('sum')}`
}

export function priceText(t: Translate, type: string, price: number | null): string {
  if (type === 'ask' || price === null) return t('askPrice')
  return type === 'from' ? t('priceFrom', { price: money(t, price) }) : money(t, price)
}

export const shortTime = (value: string | null) => value?.slice(0, 5) ?? ''

export const hoursText = (opens: string | null, closes: string | null) =>
  opens && closes ? `${shortTime(opens)} – ${shortTime(closes)}` : ''

// Is it open now? The mall is in Tashkent, so the visitor's own time zone is not used.
export function isOpenNow(opens: string | null, closes: string | null): boolean | null {
  if (!opens || !closes) return null
  const now = new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Tashkent', hour: '2-digit', minute: '2-digit' }).format(new Date())
  const [from, to] = [shortTime(opens), shortTime(closes)]
  // A shop can close after midnight (for example 10:00 – 02:00).
  return from <= to ? now >= from && now < to : now >= from || now < to
}

const UZ_MONTHS = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr']
const CYR_MONTHS = ['январ', 'феврал', 'март', 'апрел', 'май', 'июн', 'июл', 'август', 'сентябр', 'октябр', 'ноябр', 'декабр']

// Browsers have poor Uzbek date data, so Uzbek dates are built by hand.
export function dateText(lang: Lang, iso: string): string {
  const date = new Date(iso)
  if (lang === 'uz-lat') return `${date.getDate()}-${UZ_MONTHS[date.getMonth()]}`
  if (lang === 'uz-cyr') return `${date.getDate()}-${CYR_MONTHS[date.getMonth()]}`
  return date.toLocaleDateString(lang === 'ru' ? 'ru-RU' : 'en-GB', { day: 'numeric', month: 'long' })
}

// Only web links from the API are put into href, never "javascript:" ones.
export const safeUrl = (url: string | null | undefined) => (url && /^https?:\/\//i.test(url) ? url : undefined)
