import type { CongestionLevel } from './types'

export const congestionColors: Record<CongestionLevel, string> = {
  Low: '#18845a',
  Moderate: '#ac690a',
  High: '#cc443b',
}

export function formatHour(hour: number) {
  return `${String(hour % 24).padStart(2, '0')}:00`
}
