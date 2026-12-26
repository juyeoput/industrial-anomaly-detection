const PEOPLE = [
  {
    initials: "JL",
    name: "Juyeop (Jay) Lee",
    field: "Computer Science",
    work: [
      "Built and evaluated the anomaly detection models",
      "Analyzed per-fault detection performance and sensor deviations",
      "Developed the model server, backend and monitoring screen",
      "Deployed the service with Docker on AWS",
    ],
  },
  {
    initials: "YN",
    name: "Yoonseo Nam",
    field: "Chemical Engineering",
    work: [
      "Analyzed each fault from a chemical process perspective",
      "Wrote the fault scenario documents",
      "Validated the findings statistically across simulation runs",
    ],
  },
  {
    initials: "HK",
    name: "Hyeonbeom Kim",
    field: "Industrial Engineering",
    work: [
      "Analyzed process bottlenecks",
      "Proposed operation strategies",
      "Designed OEE and energy KPIs",
    ],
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
            <p className="muted">{p.field}</p>
            <ul className="work">
              {p.work.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </article>
        ))}
      </div>
    </>
  );
}
