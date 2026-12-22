import { useEffect, useState, type DependencyList } from 'react'

type State<T> = { data: T | null; error: string | null; loading: boolean }

// Runs an async loader when the dependencies change. Ignores answers that arrive late.
export function useAsync<T>(loader: () => Promise<T>, deps: DependencyList): State<T> {
  const [state, setState] = useState<State<T>>({ data: null, error: null, loading: true })

  useEffect(() => {
    let active = true
    setState((prev) => ({ ...prev, loading: true, error: null }))
    loader()
      .then((data) => active && setState({ data, error: null, loading: false }))
      .catch((err: unknown) =>
        active && setState({ data: null, error: err instanceof Error ? err.message : 'error', loading: false }),
      )
    return () => {
      active = false
    }
    // The caller lists what should trigger a reload.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps)

  return state
}
