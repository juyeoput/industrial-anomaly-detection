// readable names for the TEP variables
const XMEAS = [
  'A feed flow', 'D feed flow', 'E feed flow', 'A and C feed flow', 'Recycle flow',
  'Reactor feed rate', 'Reactor pressure', 'Reactor level', 'Reactor temperature', 'Purge rate',
  'Separator temperature', 'Separator level', 'Separator pressure', 'Separator underflow', 'Stripper level',
  'Stripper pressure', 'Stripper underflow', 'Stripper temperature', 'Stripper steam flow', 'Compressor work',
  'Reactor cooling water temp', 'Separator cooling water temp',
  ...['A', 'B', 'C', 'D', 'E', 'F'].map((c) => `Reactor feed analysis ${c}`),
  ...['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H'].map((c) => `Purge gas analysis ${c}`),
  ...['D', 'E', 'F', 'G', 'H'].map((c) => `Product analysis ${c}`),
]

const XMV = [
  'D feed valve', 'E feed valve', 'A feed valve', 'A and C feed valve', 'Compressor recycle valve',
  'Purge valve', 'Separator liquid valve', 'Stripper product valve', 'Stripper steam valve',
  'Reactor cooling water flow', 'Condenser cooling water flow',
]

export const RECORDINGS: Record<string, string> = {
  normal: 'Normal operation',
  fault1: 'Fault 1 · A/C feed ratio',
  fault6: 'Fault 6 · A feed loss',
}

export const MODELS: Record<string, string> = {
  pca: 'PCA',
  ae: 'Autoencoder',
}

export function sensorName(id: string) {
  const [kind, number] = id.split('_')
  return (kind === 'xmeas' ? XMEAS : XMV)[Number(number) - 1] ?? id
}

export function sensorTag(id: string) {
  const [kind, number] = id.split('_')
  return `${kind.toUpperCase()}(${number})`
}

// one sample = 3 minutes of plant time
export function plantTime(sample: number) {
  const minutes = sample * 3
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(Math.floor(minutes / 60))}:${pad(minutes % 60)}`
}

export function duration(samples: number) {
  const minutes = samples * 3
  return minutes < 60 ? `${minutes} min` : `${Math.floor(minutes / 60)} h ${minutes % 60} min`
}
