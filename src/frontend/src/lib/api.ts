// The API is on another origin (localhost:8000 in dev). The trailing slash is removed
// so "http://host/" + "/api/..." does not become "//api/...".
export const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? '').replace(/\/$/, '')

export type Lang = 'uz-lat' | 'uz-cyr' | 'ru' | 'en'
export type Paginated<T> = { count: number; next: string | null; previous: string | null; results: T[] }
export type Category = { id: string; slug: string; name: string }
export type Rating = { average: number | null; count: number }
export type Video = { id: string; title: string; file: string | null; url: string | null }
export type ShopRef = { id: string; slug: string; name: string }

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
  photos: string[]
  videos: Video[]
  rating: Rating
}

export type InstagramPost = {
  id: string
  url: string
  kind: 'post' | 'video'
  title: string
  cover: string | null
  shop: ShopRef | null
}

export type SpaceStatus = 'for_rent' | 'opening_soon' | 'repair'
// A place on the floor without a shop, marked by the mall admin.
export type Space = { zone_id: string; status: SpaceStatus; area_m2: number | null; phone: string }

export type Floor = {
  id: string
  number: number
  name: string
  description: string
  map_svg: string | null
  // Missing on a backend without spaces.
  spaces?: Space[]
  photos: { id: string; image: string }[]
}

export type Shop = {
  id: string
  slug: string
  name: string
  category: Category
  floor: { id: string; number: number; name: string }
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
  id: string
  kind: 'product' | 'service'
  name: string
  price_type: 'fixed' | 'from' | 'ask'
  price: number | null
  is_available: boolean
  sellable_quantity: number | null
  // Not sent by the API yet (docs/BACKEND_BRIEF.md B1). Shown as soon as it appears.
  image?: string | null
}

export type ItemDetail = Item & { shop: ShopRef; videos: Video[]; rating: Rating }

export type Promotion = {
  id: string
  title: string
  discount_percent: number | null
  banner: string | null
  starts_at: string
  ends_at: string
  shop: ShopRef
}

export type News = { id: string; title: string; text: string; image: string | null; published_at: string }

export type ShopDetail = Shop & {
  description: string
  photos: string[]
  items: Item[]
  promotions: Promotion[]
  instagram_posts: InstagramPost[]
  videos: Video[]
  rating: Rating
}

export type Comment = {
  id: string
  author: string
  rating: number | null
  text: string
  is_buyer: boolean
  is_mine: boolean
  reply: string
  created_at: string
}

export type User = {
  id: string
  name: string
  phone: string
  email: string
  role: 'customer' | 'tenant' | 'admin'
  phone_verified: boolean
  email_verified: boolean
  telegram_linked: boolean
  can_buy: boolean
}

export type CartLine = {
  id: string
  item_id: string
  name: string
  kind: 'product' | 'service'
  price_type: 'fixed' | 'from' | 'ask'
  unit_price: number | null
  quantity: number
  line_total: number | null
  problem: string | null
  image?: string | null
}

export type Cart = {
  shops: { shop: ShopRef; lines: CartLine[]; subtotal: number; has_unpriced: boolean }[]
  total: number
  has_unpriced: boolean
}

export type Order = {
  id: string
  number: string
  // floor and zone_id are null when the site no longer shows the shop.
  shop: { id: string; name: string; slug?: string | null; floor?: { id: string; number: number; name: string } | null; zone_id?: string | null }
  status: 'new' | 'accepted' | 'ready' | 'done' | 'cancelled'
  total: number
  has_unpriced_items: boolean
  created_at: string
  lines: { name: string; quantity: number; unit_price: number | null; price_type: string; image?: string | null }[]
}

export type ServerError = { field?: string; message: string }

// Django answers errors as {detail: "..."}, {detail: [...]} or {field: ["..."]}.
export class ApiError extends Error {
  status: number
  errors: ServerError[]
  constructor(status: number, errors: ServerError[]) {
    super(errors[0]?.message ?? `HTTP ${status}`)
    this.status = status
    this.errors = errors
  }
}

function parseErrors(body: unknown): ServerError[] {
  if (!body || typeof body !== 'object') return []
  return Object.entries(body).flatMap(([key, value]) =>
    [value]
      .flat()
      .filter((v): v is string => typeof v === 'string')
      .map((message) => ({ field: key === 'detail' || key === 'non_field_errors' ? undefined : key, message })),
  )
}

// The access token lives only in memory (not in localStorage). The refresh token is an
// httpOnly cookie that only the API can read.
let accessToken: string | null = null
let refreshing: Promise<boolean> | null = null

export function setAccessToken(token: string | null): void {
  accessToken = token
}

let sessionEnded: () => void = () => {}

export function onSessionEnded(handler: () => void): void {
  sessionEnded = handler
}

// The refresh token rotates on every use, so parallel callers must share one request.
export function refreshAccessToken(): Promise<boolean> {
  refreshing ??= fetch(`${API_BASE_URL}/api/v1/auth/refresh/`, {
    method: 'POST',
    credentials: 'include',
    headers: { 'X-Requested-With': 'XMLHttpRequest' },
  })
    .then(async (response) => {
      if (response.ok) {
        accessToken = ((await response.json()) as { access: string }).access
      } else if (response.status === 401) {
        // Only 401 means the session is over; a 429 or 500 must not sign the person out.
        accessToken = null
        sessionEnded()
      }
      return response.ok
    })
    .catch(() => false)
    .finally(() => {
      refreshing = null
    })
  return refreshing
}

export async function api<T>(
  path: string,
  options: { method?: 'GET' | 'POST' | 'PATCH' | 'DELETE'; body?: unknown; lang?: Lang } = {},
  retry = true,
): Promise<T> {
  const { method = 'GET', body, lang } = options
  const url = new URL(`${API_BASE_URL}/api/v1/${path}`, window.location.origin)
  if (lang) url.searchParams.set('lang', lang)

  const headers: Record<string, string> = { Accept: 'application/json' }
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  const sentToken = accessToken
  if (sentToken) headers.Authorization = `Bearer ${sentToken}`

  const response = await fetch(url, {
    method,
    headers,
    // The refresh cookie is needed only by the auth endpoints.
    credentials: path.startsWith('auth/') ? 'include' : 'same-origin',
    body: body === undefined ? undefined : JSON.stringify(body),
  })
  // The access token expires after 15 minutes: on 401 refresh once and repeat. If the session
  // is over, the repeat goes without a token, so public pages and logout still work.
  if (response.status === 401 && retry && sentToken) {
    // Another request may have refreshed or ended the session already.
    if (accessToken === sentToken) await refreshAccessToken()
    return api<T>(path, options, false)
  }
  const text = await response.text()
  let data: unknown = null
  try {
    data = text ? JSON.parse(text) : null
  } catch {
    // A proxy or server crash can answer with HTML.
  }
  if (!response.ok) {
    const errors = parseErrors(data)
    if (response.status === 429 && !errors.some((e) => /just sent/i.test(e.message))) {
      throw new ApiError(429, [{ message: 'throttled' }])
    }
    throw new ApiError(response.status, errors)
  }
  return data as T
}
