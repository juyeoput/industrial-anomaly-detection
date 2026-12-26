import { FIRST_SAMPLE } from "../api";
import { plantTime } from "../sensors";

const LAST_SAMPLE = 960;
const LEFT = 56,
  RIGHT = 872,
  TOP = 10,
  BOTTOM = 300;

// log scale: normal scores are around 0.04, fault scores can be above 10
export default function ScoreChart({
  scores,
  threshold,
}: {
  scores: number[];
  threshold: number | null;
}) {
  const low = Math.log10(0.01);
  const high = Math.log10(Math.max(1, ...scores) * 1.5);
  const x = (sample: number) => LEFT + ((RIGHT - LEFT) * sample) / LAST_SAMPLE;
  const y = (value: number) =>
    BOTTOM -
    ((Math.log10(Math.max(value, 0.01)) - low) / (high - low)) * (BOTTOM - TOP);
  const points = scores
    .map((s, i) => `${x(FIRST_SAMPLE + i)},${y(s)}`)
    .join(" ");
  const ticks = [0.01, 0.1, 1, 10, 100].filter((t) => Math.log10(t) <= high);

  return (
    <svg
      viewBox="0 0 900 335"
      role="img"
      aria-label="Anomaly score over plant time"
      className="chart"
    >
      {ticks.map((t) => (
        <g key={t}>
          <line x1={LEFT} x2={RIGHT} y1={y(t)} y2={y(t)} className="grid" />
          <text x={LEFT - 8} y={y(t) + 4} textAnchor="end">
            {t}
          </text>
        </g>
      ))}
      {[0, 160, 320, 480, 640, 800, 960].map((s) => (
        <text key={s} x={x(s)} y={322} textAnchor="middle">
          {plantTime(s)}
        </text>
      ))}
      {threshold !== null && (
        <>
          <line
            x1={LEFT}
            x2={RIGHT}
            y1={y(threshold)}
            y2={y(threshold)}
            className="limit"
          />
          <text x={RIGHT} y={y(threshold) - 8} textAnchor="end">
            threshold {threshold.toFixed(4)}
          </text>
        </>
      )}
      <polyline points={points} className="score" />
    </svg>
  );
}
