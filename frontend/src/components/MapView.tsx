import { Maximize, MapPin, Minus, Plus } from 'lucide-react'
import { latLngBounds } from 'leaflet'
import { Fragment, useCallback, useEffect, useState } from 'react'
import { CircleMarker, MapContainer, Polyline, TileLayer, Tooltip, useMap } from 'react-leaflet'
import { congestionColors } from '../traffic'
import type { Corridor } from '../types'

function NetworkControls({ corridors }: { corridors: Corridor[] }) {
  const map = useMap()
  const fitNetwork = useCallback(() => {
    map.fitBounds(latLngBounds(corridors.flatMap(corridor => corridor.route_coordinates)), {
      padding: [30, 30], animate: false,
    })
  }, [corridors, map])

  useEffect(() => {
    const resize = new ResizeObserver(() => {
      map.invalidateSize({ pan: false })
      fitNetwork()
    })
    resize.observe(map.getContainer())
    return () => resize.disconnect()
  }, [fitNetwork, map])

  return (
    <div className="map-controls" aria-label="Map controls">
      <button type="button" aria-label="Zoom in" title="Zoom in" onClick={() => map.zoomIn()}><Plus size={17} /></button>
      <button type="button" aria-label="Zoom out" title="Zoom out" onClick={() => map.zoomOut()}><Minus size={17} /></button>
      <button
        type="button" aria-label="Fit all corridors" title="Fit all corridors"
        onClick={fitNetwork}
      ><Maximize size={15} /></button>
    </div>
  )
}

interface Props {
  corridors: Corridor[]
  selected: Corridor
  onSelect: (id: number) => void
}

export default function MapView({ corridors, selected, onSelect }: Props) {
  const [tileUnavailable, setTileUnavailable] = useState(false)
  const routeOrder = [...corridors.filter(corridor => corridor.id !== selected.id), selected]

  return (
    <section className="card map-card" aria-labelledby="map-title">
      <div className="panel-heading map-heading">
        <div>
          <h2 id="map-title">Corridor map</h2>
          <p>Select a corridor on the map to explore its traffic profile.</p>
        </div>
        <span className="map-region"><MapPin size={15} aria-hidden="true" /> Twin Cities</span>
      </div>
      <div className="map-frame" role="region" aria-label="Interactive congestion map of the Twin Cities">
        <MapContainer center={[44.93, -93.27]} zoom={11} minZoom={6} maxZoom={18} zoomControl={false} scrollWheelZoom={false}>
          <TileLayer
            url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            eventHandlers={{ loading: () => setTileUnavailable(false), tileerror: () => setTileUnavailable(true) }}
          />
          {routeOrder.map(corridor => {
            const active = corridor.id === selected.id
            const color = congestionColors[corridor.congestion_level]
            return (
              <Fragment key={corridor.id}>
                <Polyline
                  positions={corridor.route_coordinates}
                  pathOptions={{ color: 'white', weight: active ? 11 : 8, opacity: 0.94 }}
                  interactive={false}
                />
                <Polyline
                  positions={corridor.route_coordinates}
                  pathOptions={{ color, weight: active ? 7 : 4, opacity: 1 }}
                  eventHandlers={{ click: () => onSelect(corridor.id) }}
                >
                  <Tooltip sticky>{corridor.name} · {corridor.congestion_level}</Tooltip>
                </Polyline>
              </Fragment>
            )
          })}
          {([selected.route_coordinates[0], selected.route_coordinates.at(-1)] as const).map((point, index) => (
            point && <CircleMarker key={index} center={point} radius={5} interactive={false}
              pathOptions={{ color: congestionColors[selected.congestion_level], weight: 3, fillColor: '#fff', fillOpacity: 1 }} />
          ))}
          <NetworkControls corridors={corridors} />
        </MapContainer>
        {tileUnavailable && <span className="map-notice" role="status">Some base map tiles are unavailable</span>}
      </div>
      <div className="map-footer">
        <ul className="legend" aria-label="Congestion legend">
          {Object.entries(congestionColors).map(([level, color]) => (
            <li key={level}><span className="legend-dot" style={{ backgroundColor: color }} />{level}</li>
          ))}
        </ul>
        <span>Approximate route traces</span>
      </div>
    </section>
  )
}
