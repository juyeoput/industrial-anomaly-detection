import { useEffect, useState } from 'react'
import { getAlarms, getStatus, startReplay, stopReplay, type Alarm, type ReplayStatus } from '../api'
import AlarmHistory from '../components/AlarmHistory'
import ScoreChart from '../components/ScoreChart'
import TopSensors from '../components/TopSensors'
import { MODELS, RECORDINGS, plantTime } from '../sensors'

export default function Monitor() {
  const [status, setStatus] = useState<ReplayStatus | null>(null)
  const [alarms, setAlarms] = useState<Alarm[]>([])
  const [selected, setSelected] = useState('fault6')
  const [model, setModel] = useState('pca')
  const [offline, setOffline] = useState(false)

  // polling is enough here, a new sample arrives every 0.2 s
  useEffect(() => {
    const refresh = async () => {
      try {
        const [s, a] = await Promise.all([getStatus(), getAlarms()])
        setStatus(s)
        setAlarms(a)
        setOffline(false)
      } catch {
        setOffline(true)
      }
    }
    refresh()
    const timer = setInterval(refresh, 500)
    return () => clearInterval(timer)
  }, [])

  const alarm = status?.alarmSince != null
  let tone = 'idle', headline = 'Ready', detail = 'Choose a recording and start the replay.'
  if (offline) {
    headline = 'Server not reachable'
    detail = 'Check that the backend and the model server are running.'
  } else if (alarm) {
    tone = 'alarm'
    headline = '▲ Anomaly detected'
    detail = `Alarm on since ${plantTime(status!.alarmSince!)} · score above threshold 3 readings in a row`
  } else if (status?.latest) {
    tone = 'normal'
    headline = status.running ? 'Normal operation' : 'Replay ended'
    detail = `Plant time ${plantTime(status.sample)}`
  }

  return (
    <>
      <section className={`banner ${tone}`}>
        <div>
          <div className="headline">{headline}</div>
          <div>{detail}</div>
        </div>
        <div className="controls">
          <label htmlFor="recording">Recording</label>
          <select id="recording" value={selected} onChange={(e) => setSelected(e.target.value)}>
            {Object.entries(RECORDINGS).map(([id, label]) => <option key={id} value={id}>{label}</option>)}
          </select>
          <label htmlFor="model">Model</label>
          <select id="model" value={model} onChange={(e) => setModel(e.target.value)}>
            {Object.entries(MODELS).map(([id, label]) => <option key={id} value={id}>{label}</option>)}
          </select>
          <button className="primary" onClick={() => startReplay(selected, model).then(setStatus).catch(() => setOffline(true))}>Start replay</button>
          <button onClick={() => stopReplay().then(setStatus).catch(() => setOffline(true))} disabled={!status?.running}>Stop</button>
        </div>
      </section>

      <div className="columns">
        <section className="card wide">
          <div className="row">
            <h2>Anomaly score{status?.model ? ` · ${MODELS[status.model]}` : ''}</h2>
            <span className="hint">Blue: score · Red dashed: threshold · log scale</span>
          </div>
          <ScoreChart scores={status?.history ?? []} threshold={status?.latest?.threshold ?? null} />
        </section>
        <TopSensors sensors={status?.latest?.top_sensors ?? []} alarm={alarm} />
      </div>

      <AlarmHistory alarms={alarms} status={status} />
    </>
  )
}
