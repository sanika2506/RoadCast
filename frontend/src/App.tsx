import { CalendarDays, ChevronRight, Layers3 } from 'lucide-react'
import { lazy, Suspense, useState } from 'react'
import { Navbar } from './components/Navbar'
import { PanelStatus } from './components/PanelStatus'
import { SavedRoutesPanel } from './components/SavedRoutesPanel'
import { api } from './services/api'
import { useRemote } from './services/useRemote'
import { congestionColors } from './traffic'

const MapView = lazy(() => import('./components/MapView'))
const ReliabilityChart = lazy(() => import('./components/ReliabilityChart'))

export default function App() {
  const [selectedId, setSelectedId] = useState<number>()
  const { result, retry } = useRemote(api.corridors)
  const corridors = result.status === 'ready' ? result.data : []
  const selected = corridors.find(corridor => corridor.id === selectedId) ?? corridors[0]

  return (
    <>
      <a className="skip-link" href="#overview">Skip to dashboard</a>
      <Navbar />
      <main id="overview" className="page-width">
        <div className="intro">
          <div>
            <p className="eyebrow">Travel reliability dashboard</p>
            <h1>Corridor overview</h1>
            <p className="intro-description">Explore congestion and find the most reliable time to travel across the Twin Cities.</p>
          </div>
          <div className="dataset-label">
            <CalendarDays size={18} aria-hidden="true" />
            <span><strong>2024 dataset</strong><small>Simulated traffic</small></span>
          </div>
        </div>
        {result.status === 'loading' && <div className="card"><PanelStatus message="Loading the corridor network…" /></div>}
        {result.status === 'error' && <div className="card"><PanelStatus message={result.message} retry={retry} /></div>}
        {result.status === 'ready' && !selected && <div className="card"><PanelStatus message="No corridors are available." /></div>}
        {selected && (
          <div className="dashboard-grid">
            <aside className="sidebar" aria-label="Corridors and saved commutes">
              <section className="card corridor-card" aria-labelledby="corridor-title">
                <div className="sidebar-heading">
                  <div className="heading-with-icon"><Layers3 size={18} aria-hidden="true" /><h2 id="corridor-title">Corridors</h2></div>
                  <span className="count">{corridors.length}</span>
                </div>
                <ul className="corridor-list">
                  {corridors.map(corridor => (
                    <li key={corridor.id}>
                      <button className="corridor-choice" type="button" aria-pressed={corridor.id === selected.id}
                        onClick={() => setSelectedId(corridor.id)}>
                        <span className="corridor-traffic" style={{ backgroundColor: congestionColors[corridor.congestion_level] }} />
                        <span className="corridor-info">
                          <strong>{corridor.name}</strong>
                          <span>{corridor.distance_km.toFixed(1)} km <span className="mx-0.5" aria-hidden="true">·</span> {corridor.congestion_level}</span>
                        </span>
                        <ChevronRight className="choice-arrow" size={16} aria-hidden="true" />
                      </button>
                    </li>
                  ))}
                </ul>
              </section>
              <SavedRoutesPanel corridors={corridors} selected={selected} onSelect={setSelectedId} />
            </aside>
            <div className="main-panels">
              <Suspense fallback={<div className="card"><PanelStatus message="Loading the corridor map…" /></div>}>
                <MapView corridors={corridors} selected={selected} onSelect={setSelectedId} />
              </Suspense>
              <Suspense fallback={<div className="card"><PanelStatus message="Loading corridor analytics…" /></div>}>
                <ReliabilityChart key={selected.id} corridor={selected} />
              </Suspense>
            </div>
          </div>
        )}
        <footer className="footer">RoadCast · Twin Cities travel reliability</footer>
      </main>
    </>
  )
}
