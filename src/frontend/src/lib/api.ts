// The API is on another origin (localhost:8000 in dev, DigitalOcean in production).
// Trailing slash removed so "http://host/" + "/api/..." does not become "//api/...".
export const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? '').replace(/\/$/, '')

export type Lang = 'uz-lat' | 'uz-cyr' | 'ru' | 'en'

export type Paginated<T> = { count: number; next: string | null; previous: string | null; results: T[] }

export type Category = { id: number; slug: string; name: string }

export type Mall = {
  name: string
  address: string
  phone: string
  opens_at: string | null
  closes_at: string | null
  latitude: string | null
  longitude: string | null
  website: string
  instagram: string
}

export type InstagramPost = { id: number; url: string; kind: 'post' | 'video' }

export type Floor = {
  id: number
  number: number
  name: string
  description: string
  map_svg: string | null
  photos: { id: number; image: string }[]
}

export type ShopListItem = {
  id: number
  slug: string
  name: string
  category: Category
  floor: { id: number; number: number; name: string }
  photo: string | null
  phone: string
  telegram: string
  instagram: string
  website: string
  opens_at: string | null
  closes_at: string | null
  zone_id: string
}

export type Item = {
  id: number
  kind: 'product' | 'service'
  name: string
  price_type: 'fixed' | 'from' | 'ask'
  price: number | null
  is_available: boolean
  sellable_quantity: number | null
}

export type Promotion = {
  id: number
  title: string
  discount_percent: number | null
  banner: string | null
  starts_at: string
  ends_at: string
  is_pinned: boolean
  shop: { id: number; slug: string; name: string }
}

export type ShopDetail = ShopListItem & {
  description: string
  photos: string[]
  items: Item[]
  promotions: Promotion[]
  instagram_posts: InstagramPost[]
}

// Every request is a GET to the public API. Errors are thrown as Error with a short message.
export async function getJson<T>(path: string, params: Record<string, string | undefined> = {}): Promise<T> {
  const query = new URLSearchParams()
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== '') query.set(key, value)
  }
  const suffix = query.toString() ? `?${query.toString()}` : ''
  const response = await fetch(`${API_BASE_URL}/api/v1${path}${suffix}`)
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`)
  }
  return (await response.json()) as T
}

export async function getText(url: string): Promise<string> {
  const response = await fetch(url)
  if (!response.ok) throw new Error(`HTTP ${response.status}`)
  return response.text()
}
