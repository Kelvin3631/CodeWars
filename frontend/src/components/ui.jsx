import { AlertCircle, Loader2 } from 'lucide-react'
import { useEffect, useState } from 'react'
import api, { errorMessage } from '../api'

export function ProgressBar({ value, className = '' }) {
  const v = Math.max(0, Math.min(100, Number(value) || 0))
  return (
    <div className={`h-2 w-full overflow-hidden rounded-full bg-line ${className}`} role="progressbar" aria-valuenow={v} aria-valuemin={0} aria-valuemax={100}>
      <div className="h-full rounded-full bg-gradient-to-r from-brand to-brand-neon shadow-[0_0_10px_rgb(139_92_246/0.55)] transition-all" style={{ width: `${v}%` }} />
    </div>
  )
}

export function Spinner({ label = 'Loading…' }) {
  return (
    <div className="flex items-center justify-center gap-2 p-10 text-muted">
      <Loader2 className="animate-spin text-brand-ink" size={18} /> {label}
    </div>
  )
}

export function ErrorBox({ message }) {
  if (!message) return null
  return (
    <div role="alert" className="flex items-start gap-2 rounded-lg border border-danger/40 bg-danger/10 p-3 text-sm text-red-700 dark:text-red-300">
      <AlertCircle size={16} className="mt-0.5 shrink-0" /> <span>{message}</span>
    </div>
  )
}

/** Fetch helper: returns { data, loading, error, reload }. */
export function useFetch(path, deps = []) {
  const [state, setState] = useState({ data: null, loading: true, error: '' })
  const [tick, setTick] = useState(0)
  useEffect(() => {
    let live = true
    setState((s) => ({ ...s, loading: true, error: '' }))
    api.get(path)
      .then((r) => live && setState({ data: r.data, loading: false, error: '' }))
      .catch((e) => live && setState({ data: null, loading: false, error: errorMessage(e) }))
    return () => { live = false }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [path, tick, ...deps])
  return { ...state, reload: () => setTick((t) => t + 1) }
}
