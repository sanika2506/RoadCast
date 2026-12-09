import { Bookmark, Clock3, Pencil, Plus, Trash2, X } from 'lucide-react'
import { useState } from 'react'
import type { FormEvent } from 'react'
import { api } from '../services/api'
import { useRemote } from '../services/useRemote'
import { formatHour } from '../traffic'
import type { Corridor, SavedRoute } from '../types'
import { PanelStatus } from './PanelStatus'

interface Props {
  corridors: Corridor[]
  selected: Corridor
  onSelect: (id: number) => void
}

export function SavedRoutesPanel({ corridors, selected, onSelect }: Props) {
  const { result, retry, setResult } = useRemote(api.savedRoutes)
  const [editor, setEditor] = useState<SavedRoute | 'new' | null>(null)
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')

  const routes = result.status === 'ready' ? result.data : []
  const editedRoute = editor && editor !== 'new' ? editor : undefined

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const fields = new FormData(event.currentTarget)
    const label = String(fields.get('label')).trim()
    if (!label) {
      setError('Enter a name for your commute.')
      return
    }

    setBusy(true)
    setError('')
    setNotice('')
    try {
      const saved = await api.saveRoute({
        user_label: label,
        corridor_id: Number(fields.get('corridor')),
        preferred_departure_hour: Number(fields.get('departure')),
        notes: String(fields.get('notes') ?? '').trim() || null,
      }, editedRoute?.id)
      setResult({
        status: 'ready',
        data: editedRoute ? routes.map(route => route.id === saved.id ? saved : route) : [saved, ...routes],
      })
      setEditor(null)
      setNotice(editedRoute ? 'Commute updated.' : 'Commute saved.')
    } catch (error) {
      setError(error instanceof Error ? error.message : 'Unable to save the commute.')
    } finally {
      setBusy(false)
    }
  }

  async function remove(id: number) {
    setBusy(true)
    setError('')
    setNotice('')
    try {
      await api.deleteRoute(id)
      setResult({ status: 'ready', data: routes.filter(route => route.id !== id) })
      if (editedRoute?.id === id) setEditor(null)
      setNotice('Commute deleted.')
    } catch (error) {
      setError(error instanceof Error ? error.message : 'Unable to delete the commute.')
    } finally {
      setBusy(false)
    }
  }

  function openEditor(route: SavedRoute | 'new') {
    setEditor(route)
    setError('')
    setNotice('')
  }

  return (
    <section className="card saved-card" aria-labelledby="saved-title">
      <div className="sidebar-heading">
        <div className="heading-with-icon"><Bookmark size={18} aria-hidden="true" /><h2 id="saved-title">Saved commutes</h2></div>
        {result.status === 'ready' && <span className="count">{routes.length}</span>}
      </div>
      {result.status === 'loading' && <PanelStatus message="Loading saved commutes…" />}
      {result.status === 'error' && <PanelStatus message={result.message} retry={retry} />}
      {result.status === 'ready' && (
        <>
          {routes.length === 0 && !editor && <p className="saved-empty">Save a corridor and departure time to find them again here.</p>}
          {routes.length > 0 && (
            <ul className="saved-list">
              {routes.map(route => (
                <li key={route.id}>
                  <div className="saved-row">
                    <button className="saved-select" type="button" onClick={() => onSelect(route.corridor_id)}>
                      <strong>{route.user_label}</strong>
                      <span>{route.corridor.name}</span>
                    </button>
                    <button className="icon-button" type="button" disabled={busy} aria-label={`Edit ${route.user_label}`}
                      onClick={() => openEditor(route)}><Pencil size={15} /></button>
                    <button className="icon-button delete-button" type="button" disabled={busy} aria-label={`Delete ${route.user_label}`}
                      onClick={() => void remove(route.id)}><Trash2 size={15} /></button>
                  </div>
                  <p className="saved-time"><Clock3 size={13} aria-hidden="true" /> {formatHour(route.preferred_departure_hour)} CT</p>
                  {route.notes && <p className="saved-note">{route.notes}</p>}
                </li>
              ))}
            </ul>
          )}
          {editor ? (
            <form className="commute-form" onSubmit={save} key={editedRoute?.id ?? 'new'}>
              <div className="form-heading">
                <h3>{editedRoute ? 'Edit commute' : 'New commute'}</h3>
                <button className="icon-button" type="button" aria-label="Close commute form" disabled={busy}
                  onClick={() => { setEditor(null); setError('') }}><X size={16} /></button>
              </div>
              <label>Name <input name="label" required maxLength={100} placeholder="Morning commute" defaultValue={editedRoute?.user_label} /></label>
              {editedRoute ? (
                <label>Corridor
                  <select name="corridor" defaultValue={editedRoute.corridor_id}>
                    {corridors.map(corridor => <option key={corridor.id} value={corridor.id}>{corridor.name}</option>)}
                  </select>
                </label>
              ) : (
                <div className="form-corridor">
                  <span>Corridor</span>
                  <strong>{selected.name}</strong>
                  <input type="hidden" name="corridor" value={selected.id} />
                </div>
              )}
              <label>Departure (CT)
                <select name="departure" defaultValue={editedRoute?.preferred_departure_hour ?? 8}>
                  {Array.from({ length: 24 }, (_, hour) => <option key={hour} value={hour}>{formatHour(hour)}</option>)}
                </select>
              </label>
              <label>Note <span className="optional">optional</span>
                <textarea name="notes" rows={2} maxLength={1000} defaultValue={editedRoute?.notes ?? ''} />
              </label>
              <button className="primary-button" type="submit" disabled={busy}>
                {busy ? 'Saving…' : editedRoute ? 'Save changes' : 'Save commute'}
              </button>
            </form>
          ) : (
            <button className="secondary-button add-commute" type="button" disabled={busy} onClick={() => openEditor('new')}>
              <Plus size={17} /> Save selected corridor
            </button>
          )}
          {error && <p className="saved-message error" role="alert">{error}</p>}
          {notice && <p className="saved-message" role="status">{notice}</p>}
        </>
      )}
    </section>
  )
}
