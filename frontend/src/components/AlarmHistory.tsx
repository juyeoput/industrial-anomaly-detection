import type { Alarm, ReplayStatus } from '../api'
import { MODELS, RECORDINGS, duration, plantTime, sensorName } from '../sensors'

export default function AlarmHistory({ alarms, status }: { alarms: Alarm[]; status: ReplayStatus | null }) {
  return (
    <section className="card">
      <h2>Alarm history</h2>
      <div className="scroll">
        <table>
          <thead>
            <tr><th>Logged</th><th>Recording</th><th>Model</th><th>Plant time</th><th>Top sensor</th><th>Duration</th><th>Status</th></tr>
          </thead>
          <tbody>
            {alarms.map((a, i) => {
              // only the newest row can still be ringing
              const active = i === 0 && status?.alarmSince === a.startSample && status.recording === a.recording
              const end = a.endSample ?? (active ? status!.sample : null)
              return (
                <tr key={a.id}>
                  <td>{new Date(a.createdAt).toLocaleString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}</td>
                  <td>{RECORDINGS[a.recording] ?? a.recording}</td>
                  <td>{MODELS[a.model ?? 'pca']}</td>
                  <td className="mono">{plantTime(a.startSample)}</td>
                  <td>{sensorName(a.topSensors.split(' ')[0])}</td>
                  <td>{end === null ? '–' : duration(end - a.startSample)}</td>
                  <td className={active ? 'active-cell' : 'muted'}>
                    {active ? '● Active' : a.endSample === null ? '○ Not cleared' : '○ Cleared'}
                  </td>
                </tr>
              )
            })}
            {alarms.length === 0 && <tr><td colSpan={7} className="muted">No alarms yet.</td></tr>}
          </tbody>
        </table>
      </div>
    </section>
  )
}
