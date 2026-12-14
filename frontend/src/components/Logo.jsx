import { Link } from 'react-router-dom'

/** Brand lockup: emblem image + live text (the text follows the light/dark theme). */
export default function Logo({ to = '/', size = 36 }) {
  return (
    <Link to={to} className="flex items-center gap-2.5 font-bold tracking-[0.14em]" aria-label="Code Wars home">
      <img src="/brand/logo-mark.png" alt="" width={size} height={size} style={{ height: size, width: 'auto' }}
        className="drop-shadow-[0_0_10px_rgb(139_92_246/0.55)]" />
      <span>CODE <span className="text-brand-ink">WARS</span></span>
    </Link>
  )
}
