import type { InstagramPost, Video } from '../lib/api'
import { safeUrl } from '../lib/format'
import { useLang } from '../lib/lang'

// Instagram: a cover and a play button. Nothing is loaded from Instagram until the visitor taps.
export function InstagramGrid({ posts }: { posts: InstagramPost[] }) {
  const { t } = useLang()
  return (
    <div className="reel-row">
      {posts.map((post) => (
        <a key={post.id} className="reel" href={safeUrl(post.url)} target="_blank" rel="noopener noreferrer">
          <span className="reel-cover">
            {post.cover && <img src={post.cover} alt="" loading="lazy" />}
            {post.kind === 'video' && <span className="play" aria-hidden="true" />}
          </span>
          {post.title && <strong>{post.title}</strong>}
          <span className="meta">{post.shop?.name ?? t('siteName')} · Instagram ↗</span>
        </a>
      ))}
    </div>
  )
}

// Small vertical covers beside the shop's details. Nothing plays by itself.
export function ReelStrip({ posts }: { posts: InstagramPost[] }) {
  const { t } = useLang()
  return (
    <div className="reel-strip">
      {posts.map((post) => (
        <a key={post.id} href={safeUrl(post.url)} target="_blank" rel="noopener noreferrer" aria-label={`${post.title || t('shopVideos')} · Instagram`} title={post.title}>
          <span className="reel-cover">
            {post.cover && <img src={post.cover} alt="" loading="lazy" />}
            {post.kind === 'video' && <span className="play" aria-hidden="true" />}
          </span>
        </a>
      ))}
    </div>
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
            <a className="video-link" href={safeUrl(video.url)} target="_blank" rel="noopener noreferrer">
              <span className="play" aria-hidden="true" />
              <span>{video.url ? new URL(video.url).hostname.replace('www.', '') : ''} ↗</span>
            </a>
          )}
          {video.title && <figcaption>{video.title}</figcaption>}
        </figure>
      ))}
    </div>
  )
}
