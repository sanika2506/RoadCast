import { MapPin, Route } from 'lucide-react'

export function Navbar() {
  return (
    <header className="topbar">
      <div className="page-width topbar-inner">
        <a href="#overview" className="brand" aria-label="RoadCast overview">
          <span className="brand-icon"><Route size={20} strokeWidth={2.3} aria-hidden="true" /></span>
          <span>RoadCast</span>
        </a>
        <div className="header-location">
          <MapPin size={15} aria-hidden="true" />
          <span>Minneapolis–Saint Paul, MN</span>
        </div>
      </div>
    </header>
  )
}
