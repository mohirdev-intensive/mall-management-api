import { useEffect, useRef, useState, type MouseEvent, type ReactNode } from 'react'
import type { InstagramPost, Video } from '../lib/api'
import { safeUrl } from '../lib/format'
import { useLang } from '../lib/lang'
import { Carousel } from './Carousel'

// Only a post, reel or TV link has a player; a profile link does not.
function embedUrl(url: string | null | undefined) {
  const found = url?.match(/^https:\/\/(?:www\.)?instagram\.com\/(?:[\w.]+\/)?(p|reels?|tv)\/([\w-]+)/i)
  if (!found) return null
  const kind = found[1].toLowerCase() === 'reels' ? 'reel' : found[1].toLowerCase()
  return `https://www.instagram.com/${kind}/${found[2]}/embed/`
}

function Player({ src, url, title, onClose }: { src: string; url: string; title: string; onClose: () => void }) {
  const { t } = useLang()
  const dialog = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    if (!dialog.current?.open) dialog.current?.showModal()
  }, [])
  // Removing the dialog on close removes the frame, so the video stops.
  return (
    <dialog ref={dialog} className="player" aria-label={title || 'Instagram'} onClose={onClose} onClick={(e) => e.target === e.currentTarget && e.currentTarget.close()}>
      <div className="player-head">
        <a href={url} target="_blank" rel="noopener noreferrer">{t('openInstagram')} ↗</a>
        <button type="button" onClick={() => dialog.current?.close()} aria-label={t('closePlayer')}>✕</button>
      </div>
      <iframe src={src} title={title || 'Instagram'} allow="autoplay; encrypted-media; fullscreen" allowFullScreen sandbox="allow-scripts allow-same-origin allow-popups allow-popups-to-escape-sandbox" />
    </dialog>
  )
}

// A link that opens the Instagram player on this page. Ctrl or middle click still opens a new tab.
function InstagramLink({ url, title = '', className, label, children }: { url: string | null; title?: string; className?: string; label?: string; children: ReactNode }) {
  const [open, setOpen] = useState(false)
  const src = embedUrl(url)
  const click = (e: MouseEvent) => {
    if (!src || e.ctrlKey || e.metaKey || e.shiftKey) return
    e.preventDefault()
    setOpen(true)
  }
  return (
    <>
      <a className={className} href={safeUrl(url)} target="_blank" rel="noopener noreferrer" aria-label={label} title={title || undefined} onClick={click}>
        {children}
      </a>
      {open && src && <Player src={src} url={safeUrl(url)!} title={title} onClose={() => setOpen(false)} />}
    </>
  )
}

// Instagram: a cover and a play button. Nothing is loaded from Instagram until the visitor taps.
export function InstagramGrid({ posts }: { posts: InstagramPost[] }) {
  const { t } = useLang()
  return (
    <Carousel className="reel-row">
      {posts.map((post) => (
        <InstagramLink key={post.id} className="reel" url={post.url} title={post.title}>
          <span className="reel-cover">
            {post.cover && <img src={post.cover} alt="" loading="lazy" />}
            {post.kind === 'video' && <span className="play" aria-hidden="true" />}
          </span>
          {post.title && <strong>{post.title}</strong>}
          <span className="meta">{post.shop?.name ?? t('siteName')} · Instagram</span>
        </InstagramLink>
      ))}
    </Carousel>
  )
}

// Small vertical covers beside the shop's details. Nothing plays by itself.
export function ReelStrip({ posts }: { posts: InstagramPost[] }) {
  const { t } = useLang()
  return (
    <Carousel className="reel-strip">
      {posts.map((post) => (
        <InstagramLink key={post.id} url={post.url} title={post.title} label={`${post.title || t('shopVideos')} · Instagram`}>
          <span className="reel-cover">
            {post.cover && <img src={post.cover} alt="" loading="lazy" />}
            {post.kind === 'video' && <span className="play" aria-hidden="true" />}
          </span>
        </InstagramLink>
      ))}
    </Carousel>
  )
}

// Videos uploaded or linked by the mall or a shop.
export function VideoList({ videos }: { videos: Video[] }) {
  return (
    <div className="video-grid">
      {videos.map((video) => (
        <figure key={video.id} className="card">
          {video.file ? (
            <video src={video.file} controls preload="metadata" playsInline />
          ) : (
            <InstagramLink className="video-link" url={video.url} title={video.title}>
              <span className="play" aria-hidden="true" />
              <span>{video.url ? new URL(video.url).hostname.replace('www.', '') : ''}{!embedUrl(video.url) && ' ↗'}</span>
            </InstagramLink>
          )}
          {video.title && <figcaption>{video.title}</figcaption>}
        </figure>
      ))}
    </div>
  )
}
