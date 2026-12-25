import DOMPurify from 'dompurify'
import { useEffect, useRef, type MouseEvent } from 'react'
import { TransformComponent, TransformWrapper } from 'react-zoom-pan-pinch'
import type { Shop } from '../lib/api'
import { useLang } from '../lib/lang'
import { useAsync } from '../lib/useAsync'
import { ErrorBox, Loading } from './ui'

type Props = { svgUrl: string; shops: Shop[]; selected: string | null; onSelect: (slug: string) => void }

// The SVG is checked on the server (core/svg_validation.py) and cleaned again here.
async function loadSvg(url: string) {
  const response = await fetch(url)
  if (!response.ok) throw new Error(`HTTP ${response.status}`)
  return DOMPurify.sanitize(await response.text(), { USE_PROFILES: { svg: true, svgFilters: true } })
}

export function FloorMap({ svgUrl, shops, selected, onSelect }: Props) {
  const { t } = useLang()
  const container = useRef<HTMLDivElement>(null)
  const { data: markup, error, reload } = useAsync(() => loadSvg(svgUrl), svgUrl)

  // A shape belongs to a shop only if its id is that shop's zone_id.
  useEffect(() => {
    const root = container.current
    if (!root) return
    root.querySelectorAll('.is-shop').forEach((el) => {
      el.classList.remove('is-shop', 'is-selected')
      el.removeAttribute('tabindex')
    })
    for (const shop of shops) {
      if (!shop.zone_id) continue
      const zone = root.querySelector(`[id="${CSS.escape(shop.zone_id)}"]`)
      if (!zone) continue
      zone.classList.add('is-shop')
      zone.classList.toggle('is-selected', shop.slug === selected)
      zone.setAttribute('tabindex', '0')
      zone.setAttribute('role', 'button')
      zone.setAttribute('aria-label', shop.name)
    }
  }, [markup, shops, selected])

  const pick = (target: EventTarget) => {
    const zone = (target as Element).closest('.is-shop')
    const shop = zone && shops.find((s) => s.zone_id === zone.id)
    if (shop) onSelect(shop.slug)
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
