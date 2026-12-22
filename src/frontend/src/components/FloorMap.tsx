import DOMPurify from 'dompurify'
import { useEffect, useRef, useState, type MouseEvent } from 'react'
import { TransformComponent, TransformWrapper } from 'react-zoom-pan-pinch'
import { getText } from '../lib/api'
import { useLang } from '../lib/LanguageContext'

type Props = {
  svgUrl: string
  // The shop's zone_id: the id of its element in the SVG. It is highlighted on the map.
  selectedZone?: string
  onSelectZone?: (zoneId: string) => void
}

// Shows a floor plan (SVG) that the admin uploaded. The SVG is checked on the server
// (core/svg_validation.py) and cleaned again here with DOMPurify before it is placed in the page.
export function FloorMap({ svgUrl, selectedZone, onSelectZone }: Props) {
  const { t } = useLang()
  const [markup, setMarkup] = useState<string | null>(null)
  const [error, setError] = useState(false)
  const container = useRef<HTMLDivElement>(null)

  useEffect(() => {
    let active = true
    getText(svgUrl)
      .then((text) => {
        if (active) setMarkup(DOMPurify.sanitize(text, { USE_PROFILES: { svg: true, svgFilters: true } }))
      })
      .catch(() => active && setError(true))
    return () => {
      active = false
    }
  }, [svgUrl])

  // Mark the selected shop's element. Runs after the SVG is in the page.
  useEffect(() => {
    const root = container.current
    if (!root || !markup) return
    root.querySelectorAll('.is-selected').forEach((el) => el.classList.remove('is-selected'))
    if (selectedZone) {
      const element = root.querySelector(`[id="${CSS.escape(selectedZone)}"]`)
      element?.classList.add('is-selected')
    }
  }, [markup, selectedZone])

  const handleClick = (event: MouseEvent<HTMLDivElement>) => {
    if (!onSelectZone) return
    const target = event.target as Element
    const zone = target.closest('[id]')
    if (zone?.id) onSelectZone(zone.id)
  }

  if (error) return <p role="alert">{t('error')}</p>
  if (!markup) return <p>{t('loading')}</p>

  return (
    <TransformWrapper minScale={1} maxScale={6} centerOnInit>
      <TransformComponent wrapperClass="map-wrapper" contentClass="map-content">
        <div
          ref={container}
          className="floor-map"
          onClick={handleClick}
          // Safe: the markup was sanitized with DOMPurify just above.
          dangerouslySetInnerHTML={{ __html: markup }}
        />
      </TransformComponent>
    </TransformWrapper>
  )
}
