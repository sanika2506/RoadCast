import { Clock3, Gauge, Timer, Waypoints } from 'lucide-react'
import { useCallback } from 'react'
import {
  Area, Bar, CartesianGrid, ComposedChart, ReferenceArea, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { api } from '../services/api'
import { useRemote } from '../services/useRemote'
import { formatHour } from '../traffic'
import type { Corridor, HourlyAnalytics } from '../types'
import { PanelStatus } from './PanelStatus'

function bestDeparture(rows: HourlyAnalytics[]) {
  return rows.reduce((best, row) => {
    const bestMinutes = best.avg_travel_time_mins + best.buffer_time_mins
    const rowMinutes = row.avg_travel_time_mins + row.buffer_time_mins
    return rowMinutes < bestMinutes ? row : best
  })
}

export default function ReliabilityChart({ corridor }: { corridor: Corridor }) {
  const load = useCallback((signal: AbortSignal) => api.analytics(corridor.id, signal), [corridor.id])
  const { result, retry } = useRemote(load)
  const rows = result.status === 'ready' ? result.data : []
  const best = rows.length ? bestDeparture(rows) : undefined
  const departure = best ? `${formatHour(best.hour_of_day)}–${formatHour(best.hour_of_day + 1)}` : '—'

  return (
    <section className="card chart-card" aria-labelledby="chart-title">
      <div className="panel-heading">
        <p className="eyebrow">Selected corridor</p>
        <h2 id="chart-title">{corridor.name}</h2>
        <p>Typical travel time and the extra minutes to budget for delays.</p>
      </div>
      <dl className="metric-grid">
        <div title="Share of simulated trips within 35% of free-flow time">
          <dt><Gauge size={16} /> Reliability</dt>
          <dd>{corridor.reliability_score}<span> / 100</span></dd>
        </div>
        <div>
          <dt><Waypoints size={16} /> Distance</dt>
          <dd>{corridor.distance_km.toFixed(1)}<span> km</span></dd>
        </div>
        <div title="Hour with the lowest average travel time plus buffer">
          <dt><Clock3 size={16} /> Best departure</dt>
          <dd>{departure}{best && <span> CT</span>}</dd>
        </div>
      </dl>
      <div className="chart-section">
        <div className="chart-header">
          <h3>Hourly travel time</h3>
          <ul className="legend" aria-label="Chart series">
            <li><span className="legend-dot chart-average" />Average</li>
            <li><span className="legend-dot chart-buffer" />95% buffer</li>
          </ul>
        </div>
        {result.status === 'loading' && <PanelStatus message="Loading the hourly traffic profile…" />}
        {result.status === 'error' && <PanelStatus message={result.message} retry={retry} />}
        {result.status === 'ready' && !best && <PanelStatus message="Hourly data is unavailable for this corridor." />}
        {best && (
          <>
            <div className="chart" aria-label="Average travel time and delay buffer in minutes by hour, Central Time">
              <ResponsiveContainer width="100%" height={252} minWidth={0}>
                <ComposedChart data={rows} margin={{ top: 12, right: 12, bottom: 5, left: 0 }}>
                  <defs>
                    <linearGradient id="travelFill" x1="0" x2="0" y1="0" y2="1">
                      <stop offset="0%" stopColor="#227462" stopOpacity={0.26} />
                      <stop offset="100%" stopColor="#227462" stopOpacity={0.04} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid stroke="#e5e9e3" strokeDasharray="4 4" vertical={false} />
                  <XAxis dataKey="hour_of_day" type="number" domain={[-0.5, 23.5]} ticks={[0, 4, 8, 12, 16, 20, 23]}
                    tickFormatter={formatHour} tickLine={false} stroke="#65746d" fontSize={11} tickMargin={10} />
                  <YAxis width={42} tickFormatter={(value: number) => `${value}m`} axisLine={false}
                    tickLine={false} allowDecimals={false} stroke="#65746d" fontSize={11} />
                  <ReferenceArea x1={best.hour_of_day - 0.5} x2={best.hour_of_day + 0.5} fill="#c5d699" fillOpacity={0.55} />
                  <Tooltip labelFormatter={value => formatHour(Number(value))}
                    formatter={(value, name) => [`${value} min`, name]} />
                  <Area type="monotone" dataKey="avg_travel_time_mins" name="Average travel time"
                    stroke="#227462" strokeWidth={2.5} fill="url(#travelFill)" isAnimationActive={false} />
                  <Bar dataKey="buffer_time_mins" name="95% buffer" fill="#bd6f3c" maxBarSize={15}
                    radius={[3, 3, 0, 0]} isAnimationActive={false} />
                </ComposedChart>
              </ResponsiveContainer>
            </div>
            <p className="chart-note">
              <Timer size={15} aria-hidden="true" />
              At {formatHour(best.hour_of_day)} CT, plan for {(best.avg_travel_time_mins + best.buffer_time_mins).toFixed(1)} min including the buffer.
            </p>
          </>
        )}
      </div>
    </section>
  )
}
