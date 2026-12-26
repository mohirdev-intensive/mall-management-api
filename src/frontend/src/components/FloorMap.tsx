import DOMPurify from 'dompurify'
import { useEffect, useRef, type MouseEvent } from 'react'
import { TransformComponent, TransformWrapper } from 'react-zoom-pan-pinch'
import type { Shop, Space } from '../lib/api'
import { useLang } from '../lib/lang'
import { useAsync } from '../lib/useAsync'
import { ErrorBox, Loading } from './ui'

type Props = {
  svgUrl: string
  shops: Shop[]
  spaces: Space[]
  // False until the shops are loaded, so a shop is not shown as unknown for a moment.
  shopsLoaded: boolean
  onUnknownPlaces: (found: boolean) => void
  selected: string | null
  selectedZone: string | null
  onSelect: (slug: string) => void
  onSelectZone: (zoneId: string) => void
}

// Stripes mark a place for rent, so it does not differ from a shop by colour only.
function addHatch(svg: SVGSVGElement) {
  if (svg.querySelector('#space-hatch')) return
  const make = (name: string, attributes: Record<string, string>) => {
    const el = document.createElementNS('http://www.w3.org/2000/svg', name)
    Object.entries(attributes).forEach(([key, value]) => el.setAttribute(key, value))
    return el
  }
  const pattern = make('pattern', { id: 'space-hatch', width: '14', height: '14', patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(45)' })
  pattern.append(make('rect', { width: '14', height: '14', class: 'hatch-bg' }), make('rect', { width: '5', height: '14', class: 'hatch-line' }))
  const defs = make('defs', {})
  defs.append(pattern)
  svg.prepend(defs)
}

// The SVG is checked on the server (core/svg_validation.py) and cleaned again here.
async function loadSvg(url: string) {
  const response = await fetch(url)
  if (!response.ok) throw new Error(`HTTP ${response.status}`)
  return DOMPurify.sanitize(await response.text(), { USE_PROFILES: { svg: true, svgFilters: true } })
}

export function FloorMap({ svgUrl, shops, spaces, shopsLoaded, selected, selectedZone, onSelect, onSelectZone, onUnknownPlaces }: Props) {
  const { t } = useLang()
  const container = useRef<HTMLDivElement>(null)
  const { data: markup, error, reload } = useAsync(() => loadSvg(svgUrl), svgUrl)

  // A shape belongs to a shop or a space only if its id is that zone_id. A shop wins.
  useEffect(() => {
    const root = container.current
    if (!root) return
    root.querySelectorAll('.is-shop, .is-space').forEach((el) => {
      el.classList.remove('is-shop', 'is-space', 'is-selected', 'space-for_rent', 'space-opening_soon', 'space-repair', 'space-unknown')
      el.removeAttribute('tabindex')
      el.removeAttribute('role')
      el.removeAttribute('aria-label')
    })
    const svg = root.querySelector('svg')
    if (svg) addHatch(svg)
    for (const space of spaces) {
      const zone = root.querySelector(`[id="${CSS.escape(space.zone_id)}"]`)
      if (!zone) continue
      zone.classList.add('is-space', `space-${space.status}`)
      zone.classList.toggle('is-selected', space.zone_id === selectedZone)
      zone.setAttribute('tabindex', '0')
      zone.setAttribute('role', 'button')
      zone.setAttribute('aria-label', t(`space_${space.status}`))
    }
    for (const shop of shops) {
      if (!shop.zone_id) continue
      const zone = root.querySelector(`[id="${CSS.escape(shop.zone_id)}"]`)
      if (!zone) continue
      zone.classList.remove('is-space', 'space-for_rent', 'space-opening_soon', 'space-repair')
      zone.classList.add('is-shop')
      zone.classList.toggle('is-selected', shop.slug === selected)
      zone.setAttribute('tabindex', '0')
      zone.setAttribute('role', 'button')
      zone.setAttribute('aria-label', shop.name)
    }
    // Shop places (by the id convention of the plans) with neither a shop nor a mark.
    const unknown = shopsLoaded ? root.querySelectorAll('[id^="shop-"]:not(.is-shop, .is-space)') : []
    unknown.forEach((zone) => {
      zone.classList.add('is-space', 'space-unknown')
      zone.classList.toggle('is-selected', zone.id === selectedZone)
      zone.setAttribute('tabindex', '0')
      zone.setAttribute('role', 'button')
      zone.setAttribute('aria-label', t('space_unknown'))
    })
    onUnknownPlaces(unknown.length > 0)
  }, [markup, shops, spaces, shopsLoaded, selected, selectedZone, t, onUnknownPlaces])

  const pick = (target: EventTarget) => {
    const zone = (target as Element).closest('.is-shop, .is-space')
    if (!zone) return
    const shop = shops.find((s) => s.zone_id === zone.id)
    if (shop) onSelect(shop.slug)
    else onSelectZone(zone.id)
  }

  if (error) return <ErrorBox error={error} onRetry={reload} />
  if (markup === null) return <Loading />

  return (
    <TransformWrapper key={svgUrl} minScale={1} maxScale={6} centerOnInit doubleClick={{ disabled: true }}>
      {({ zoomIn, zoomOut, resetTransform }) => (
        <>
          <TransformComponent wrapperClass="map-wrapper" contentClass="map-content">
            <div
              ref={container}
              className="floor-map"
              onClick={(e: MouseEvent) => pick(e.target)}
              onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), pick(e.target))}
              // Safe: sanitized with DOMPurify above.
              dangerouslySetInnerHTML={{ __html: markup }}
            />
          </TransformComponent>
          <div className="map-controls">
            <button type="button" onClick={() => zoomOut()} aria-label={t('zoomOut')}>−</button>
            <button type="button" onClick={() => zoomIn()} aria-label={t('zoomIn')}>+</button>
            <button type="button" onClick={() => resetTransform()} aria-label={t('zoomReset')}>⟲</button>
          </div>
        </>
      )}
    </TransformWrapper>
  )
}
