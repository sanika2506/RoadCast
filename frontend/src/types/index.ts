export type CongestionLevel = 'Low' | 'Moderate' | 'High'

export interface Corridor {
  id: number
  name: string
  origin_lat: number
  origin_lng: number
  dest_lat: number
  dest_lng: number
  route_coordinates: [number, number][]
  distance_km: number
  reliability_score: number
  congestion_level: CongestionLevel
}

export interface HourlyAnalytics {
  hour_of_day: number
  avg_travel_time_mins: number
  buffer_time_mins: number
}

export interface CommuteInput {
  user_label: string
  corridor_id: number
  preferred_departure_hour: number
  notes: string | null
}

export interface SavedRoute extends CommuteInput {
  id: number
  created_at: string
  corridor: Corridor
}
