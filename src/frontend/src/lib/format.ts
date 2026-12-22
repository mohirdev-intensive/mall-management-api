import type { Item } from './api'
import type { TextKey } from './i18n'

// "150 000" style, with spaces between thousands. Prices are whole sums.
export function formatSum(value: number): string {
  return value.toLocaleString('en-US').replace(/,/g, ' ')
}

// Short text for the item price line, in the chosen language.
export function priceLabel(item: Item, t: (key: TextKey) => string): string {
  if (item.price_type === 'ask' || item.price === null) return t('askShop')
  const amount = `${formatSum(item.price)} ${t('sum')}`
  return item.price_type === 'from' ? `${t('priceFrom')} ${amount}` : amount
}

// "10:00:00" (from the API) -> "10:00"
export function shortTime(value: string | null): string {
  return value ? value.slice(0, 5) : ''
}
