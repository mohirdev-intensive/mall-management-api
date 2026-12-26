import { useEffect, useRef, useState, type ReactNode } from 'react'
import { useLang } from '../lib/lang'

// A row that shows a few items (--per in CSS) and moves by one item with the arrows or a swipe.
export function Carousel({ className = '', children }: { className?: string; children: ReactNode }) {
  const { t } = useLang()
  const track = useRef<HTMLDivElement>(null)
  const [edge, setEdge] = useState({ start: true, end: true })

  const measure = () => {
    const el = track.current
    if (!el) return
    const next = { start: el.scrollLeft <= 1, end: el.scrollLeft + el.clientWidth >= el.scrollWidth - 1 }
    setEdge((old) => (old.start === next.start && old.end === next.end ? old : next))
  }

  useEffect(() => {
    const observer = new ResizeObserver(measure)
    if (track.current) observer.observe(track.current)
    return () => observer.disconnect()
  }, [])
  // The number of items can change without the row changing its size.
  useEffect(() => {
    measure()
  })

  const move = (direction: 1 | -1) => {
    const el = track.current
    const first = el?.firstElementChild
    if (!el || !first) return
    el.scrollBy({ left: direction * (first.getBoundingClientRect().width + parseFloat(getComputedStyle(el).columnGap)), behavior: 'smooth' })
  }

  return (
    <div className={`carousel ${className}`}>
      <div ref={track} className="carousel-track" onScroll={measure}>{children}</div>
      {!(edge.start && edge.end) && (
        <>
          <button type="button" className="carousel-btn prev" onClick={() => move(-1)} disabled={edge.start} aria-label={t('previous')}>‹</button>
          <button type="button" className="carousel-btn next" onClick={() => move(1)} disabled={edge.end} aria-label={t('next')}>›</button>
        </>
      )}
    </div>
  )
}
