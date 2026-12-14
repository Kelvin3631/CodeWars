import { useEffect, useState } from 'react'
import api from '../api'

let cache = null

/** Which languages can be run on the server right now. Returns { runtimes, loaded }.
 *  `runtimes[slug]` is { available, via } — while loading or on error everything is treated as available. */
export function useRuntimes() {
  const [state, setState] = useState(cache ? { runtimes: cache, loaded: true } : { runtimes: {}, loaded: false })
  useEffect(() => {
    if (cache) return
    let live = true
    api.get('/runtimes')
      .then((r) => { cache = r.data; live && setState({ runtimes: r.data, loaded: true }) })
      .catch(() => live && setState({ runtimes: {}, loaded: true }))
    return () => { live = false }
  }, [])
  return state
}

export const isAvailable = (runtimes, slug) => runtimes?.[slug]?.available !== false
