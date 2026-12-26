import type { SensorShare } from '../api'
import { sensorName, sensorTag } from '../sensors'

export default function TopSensors({ sensors, alarm }: { sensors: SensorShare[]; alarm: boolean }) {
  return (
    <section className="card side">
      <div>
        <h2>{alarm ? 'Check these first' : 'Largest deviations'}</h2>
        <p className="hint">Sensors furthest from normal, last 1 hour</p>
      </div>
      {sensors.length === 0 && <p className="hint">Start a replay to see sensor readings.</p>}
      {sensors.map((s, i) => (
        <div key={s.name}>
          <div className="row">
            <span>{i + 1}. {sensorName(s.name)}</span>
            <strong>{Math.round(s.share * 100)}%</strong>
          </div>
          <div className="tag">{sensorTag(s.name)}</div>
          <div className="bar"><div className={alarm ? 'fill alarm' : 'fill'} style={{ width: `${s.share * 100}%` }} /></div>
        </div>
      ))}
      <p className="hint note">Share of total deviation. These are symptoms, not a confirmed root cause.</p>
    </section>
  )
}
