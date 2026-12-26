import { useCallback, useEffect, useState } from 'react'

type State<T> = { data: T | null; error: unknown; loading: boolean }

// Loads data when `key` changes. A slow, outdated answer is ignored.
export function useAsync<T>(load: () => Promise<T>, key: string) {
  const [state, setState] = useState<State<T> & { key: string }>({ data: null, error: null, loading: true, key })
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    let active = true
    setState((old) => ({ data: old.key === key ? old.data : null, error: null, loading: true, key }))
    load()
      .then((data) => active && setState({ data, error: null, loading: false, key }))
      .catch((error: unknown) => active && setState({ data: null, error, loading: false, key }))
    return () => {
      active = false
    }
    // `load` is a new function on every render; `key` says when the request really changes.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, attempt])

  const reload = useCallback(() => setAttempt((n) => n + 1), [])
  const stale = state.key !== key
  return { data: stale ? null : state.data, error: stale ? null : state.error, loading: stale || state.loading, reload }
}
