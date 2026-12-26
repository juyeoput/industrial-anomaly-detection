const PEOPLE = [
  {
    initials: "JL",
    name: "Juyeop (Jay) Lee",
    role: "Anomaly detection models, evaluation, backend API and monitoring UI.",
  },
  {
    initials: "YN",
    name: "Yoonseo Nam",
    role: "Process data analysis, fault scenario documents and statistical validation.",
  },
  {
    initials: "HK",
    name: "Hyeonbeom Kim",
    role: "Bottleneck analysis, operation strategy and KPI (OEE, energy) analysis.",
  },
];

export default function Contributors() {
  return (
    <>
      <h1>Contributors</h1>
      <div className="columns">
        {PEOPLE.map((p) => (
          <article key={p.name} className="card person">
            <div className="avatar" aria-hidden="true">
              {p.initials}
            </div>
            <h3>{p.name}</h3>
            <p>{p.role}</p>
          </article>
        ))}
      </div>
    </>
  );
}
