import { useState } from "react";
import Contributors from "./pages/Contributors";
import Monitor from "./pages/Monitor";

const TABS = ["Monitor", "Contributors"] as const;

export default function App() {
  const [tab, setTab] = useState<(typeof TABS)[number]>("Monitor");

  return (
    <>
      <header>
        <div>
          <div className="title">Process Anomaly Monitor</div>
          <div className="subtitle">
            Tennessee Eastman Process · simulation data
          </div>
        </div>
        <nav>
          {TABS.map((name) => (
            <button
              key={name}
              className={name === tab ? "tab active" : "tab"}
              onClick={() => setTab(name)}
            >
              {name}
            </button>
          ))}
        </nav>
        <div className="meta">52 sensors · 3 min interval</div>
      </header>
      <main>{tab === "Monitor" ? <Monitor /> : <Contributors />}</main>
    </>
  );
}
