import { useEffect, useState } from 'react'

type Result<T> =
  | { status: 'loading' }
  | { status: 'ready'; data: T }
  | { status: 'error'; message: string }

export function useRemote<T>(load: (signal: AbortSignal) => Promise<T>) {
  const [result, setResult] = useState<Result<T>>({ status: 'loading' })
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    load(controller.signal).then(
      data => { if (!controller.signal.aborted) setResult({ status: 'ready', data }) },
      error => {
        if (!controller.signal.aborted) {
          setResult({ status: 'error', message: error instanceof Error ? error.message : 'Try again.' })
        }
      },
    )
    return () => controller.abort()
  }, [load, attempt])

  function retry() {
    setResult({ status: 'loading' })
    setAttempt(previous => previous + 1)
  }

  return { result, retry, setResult }
}
