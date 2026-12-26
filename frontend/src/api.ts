export type SensorShare = { name: string; share: number }

export type ReplayStatus = {
  recording: string | null
  model: string | null
  running: boolean
  sample: number
  alarmSince: number | null
  latest: { threshold: number; alarm: boolean; top_sensors: SensorShare[] } | null
  history: number[] // one score per sample, starting at FIRST_SAMPLE
}

export type Alarm = {
  id: number
  recording: string
  model: string | null
  startSample: number
  endSample: number | null
  topSensors: string
  createdAt: string
}

export const FIRST_SAMPLE = 22

async function request<T>(url: string, method = 'GET'): Promise<T> {
  const response = await fetch(url, { method })
  if (!response.ok) throw new Error(`${response.status} ${url}`)
  return response.json()
}

export const getStatus = () => request<ReplayStatus>('/api/replay/status')
export const getAlarms = () => request<Alarm[]>('/api/alarms')
export const startReplay = (name: string, model: string) =>
  request<ReplayStatus>(`/api/replay/start?recording=${name}&model=${model}`, 'POST')
export const stopReplay = () => request<ReplayStatus>('/api/replay/stop', 'POST')
