import type { CommuteInput, Corridor, HourlyAnalytics, SavedRoute } from '../types'

const apiUrl = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/+$/, '')
const commuteStorageKey = 'roadcast.commute-key'
let commuteKey: string | undefined

function getCommuteKey() {
  if (commuteKey) return commuteKey
  const stored = localStorage.getItem(commuteStorageKey)
  if (stored && /^[a-f0-9]{64}$/.test(stored)) {
    commuteKey = stored
    return stored
  }

  const bytes = crypto.getRandomValues(new Uint8Array(32))
  const generated = Array.from(bytes, byte => byte.toString(16).padStart(2, '0')).join('')
  localStorage.setItem(commuteStorageKey, generated)
  commuteKey = generated
  return commuteKey
}

async function request<T>(path: string, options: RequestInit = {}, commutes = false): Promise<T> {
  const headers = new Headers({ Accept: 'application/json' })
  if (options.body) headers.set('Content-Type', 'application/json')
  if (commutes) headers.set('X-Commute-Key', getCommuteKey())

  const timeout = AbortSignal.timeout(60_000)
  const signal = options.signal ? AbortSignal.any([options.signal, timeout]) : timeout
  let response: Response
  try {
    response = await fetch(`${apiUrl}/api${path}`, { ...options, headers, signal })
  } catch {
    if (options.signal?.aborted) throw options.signal.reason
    if (timeout.aborted) throw new Error('RoadCast took too long to respond. Try again.')
    throw new Error('RoadCast could not reach the API. Check your connection and try again.')
  }
  if (!response.ok) {
    const payload = await response.json().catch(() => null)
    const message = typeof payload?.detail === 'string' ? payload.detail : null
    throw new Error(message || 'RoadCast could not complete this request.')
  }
  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}

export const api = {
  corridors: (signal: AbortSignal) => request<Corridor[]>('/corridors', { signal }),
  analytics: (id: number, signal: AbortSignal) =>
    request<HourlyAnalytics[]>(`/corridors/${id}/analytics`, { signal }),
  savedRoutes: (signal: AbortSignal) => request<SavedRoute[]>('/saved-routes', { signal }, true),
  saveRoute: (input: CommuteInput, id?: number) => request<SavedRoute>(
    id === undefined ? '/saved-routes' : `/saved-routes/${id}`,
    { method: id === undefined ? 'POST' : 'PUT', body: JSON.stringify(input) },
    true,
  ),
  deleteRoute: (id: number) => request<void>(`/saved-routes/${id}`, { method: 'DELETE' }, true),
}
