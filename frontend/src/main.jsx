import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import MapView, { COLORS } from "./MapView.jsx";
import "./style.css";

const get = (url) => fetch(url).then((r) => { if (!r.ok) throw new Error(`${url} (${r.status})`); return r.json(); });
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const pct = (p) => `${Math.round(p * 100)}%`;
const outcome = (v) => (v === null ? "Outcome not available" : v ? "A flood was recorded" : "No flood was recorded");

function Select({ label, value, onChange, options, disabled }) {
  return (
    <label>{label}
      <select value={value} disabled={disabled} onChange={(e) => onChange(e.target.value)}>
        {options.map(([v, text]) => <option key={v} value={v}>{text}</option>)}
      </select>
    </label>
  );
}

function App() {
  const [base, setBase] = useState(null), [geo, setGeo] = useState(null);
  const [country, setCountry] = useState(""), [state, setState] = useState("");
  const [year, setYear] = useState(""), [month, setMonth] = useState("");
  const [rows, setRows] = useState([]), [series, setSeries] = useState([]), [error, setError] = useState("");
  const fail = (e) => setError(e.message);

  useEffect(() => {
    Promise.all([get("/api/periods"), get("/api/countries"), get("/api/countries/IND/states"), get("/api/model")])
      .then(([periods, countries, states, model]) => {
        const y = Object.keys(periods).sort().at(-1);
        setBase({ periods, countries, states, model });
        setYear(y); setMonth(String(periods[y].at(-1)));
      }).catch(fail);
    Promise.all([get("/geo/asia.geojson"), get("/geo/india.geojson")])
      .then(([asia, india]) => setGeo({ asia, india })).catch(fail);
  }, []);

  useEffect(() => {
    if (!year || !month) return;
    let live = true;
    setRows([]);
    get(`/api/predictions?year=${year}&month=${month}`).then((d) => live && setRows(d.results)).catch(fail);
    return () => { live = false; };
  }, [year, month]);

  useEffect(() => {
    let live = true;
    setSeries([]);
    if (state && year) get(`/api/states/${encodeURIComponent(state)}?year=${year}`).then((d) => live && setSeries(d.results)).catch(fail);
    return () => { live = false; };
  }, [state, year]);

  if (!base) return <main><p>{error ? `Could not load data: ${error}. Check that the API is running.` : "Loading predictions…"}</p></main>;

  const names = Object.fromEntries((geo?.asia.features || []).map((f) => [f.properties.iso3, f.properties.name]));
  const risk = Object.fromEntries(rows.map((r) => [r.state, r]));
  const chosen = risk[state];
  const elsewhere = country && country !== "IND";
  const pickCountry = (c) => { setCountry(c); setState(""); };
  const pickYear = (y) => { setYear(y); if (!base.periods[y].includes(Number(month))) setMonth(String(base.periods[y].at(-1))); };

  return (
    <main>
      <header>
        <h1>Where is a flood likely to be recorded next?</h1>
        <p>State-level estimates for India, three months ahead. Other Asian countries have no predictions yet.
          This is not a forecast of migration or displacement.</p>
      </header>
      <div className="filters">
        <Select label="Continent" value="Asia" onChange={() => {}} options={[["Asia", "Asia"]]} />
        <Select label="Country" value={country} onChange={pickCountry}
          options={[["", "All of Asia"], ...base.countries.map((c) => [c.iso3, names[c.iso3] || c.iso3])]} />
        <Select label="State" value={state} onChange={setState} disabled={country !== "IND"}
          options={[["", "All states"], ...base.states.map((s) => [s, s])]} />
        <Select label="Year" value={year} onChange={pickYear} options={Object.keys(base.periods).map((y) => [y, y])} />
        <Select label="Month issued" value={month} onChange={setMonth} options={base.periods[year].map((m) => [m, MONTHS[m - 1]])} />
      </div>
      {error && <p className="warn">Something did not load: {error}. Reload the page.</p>}
      {Number(year) >= 2026 && <p className="warn">These recent forecasts are experimental and have not been checked against records.</p>}
      <p className="warn">Low does not mean safe. Low estimates have been too low in past evaluations.</p>

      <section className="split">
        <div>
          <MapView geo={geo} country={country} state={state} risk={risk} onCountry={pickCountry} onState={setState} />
          <ul className="legend">
            {Object.entries(COLORS).map(([k, c]) => <li key={k}><i style={{ background: c }} />{k === "none" ? "Insufficient Data" : k}</li>)}
          </ul>
        </div>
        <aside>
          {elsewhere ? (<><h2>{names[country] || country}</h2><p>Insufficient Data</p></>)
          : state ? (<>
            <h2>{state}</h2>
            {chosen ? (<>
              <p className="big">{pct(chosen.probability)}</p>
              <p><b>{chosen.risk_level}</b> chance of a recorded flood, {chosen.forecast_from} to {chosen.forecast_to}. {outcome(chosen.flood_recorded)}.</p>
            </>) : <p>Insufficient Data</p>}
            <h3>Month by month, {year}</h3>
            <div className="bars">
              {series.map((r) => (
                <button key={r.issue_month} onClick={() => setMonth(String(r.issue_month))}
                  aria-pressed={String(r.issue_month) === month} title={`${pct(r.probability)}, ${r.risk_level}`}>
                  <span style={{ height: `${r.probability * 100}%`, background: COLORS[r.risk_level] }} />
                  {MONTHS[r.issue_month - 1]}
                </button>))}
            </div>
          </>) : (<>
            <h2>States, highest first</h2>
            <ol>{[...rows].sort((a, b) => b.probability - a.probability).map((r) => (
              <li key={r.state}><button onClick={() => { setCountry("IND"); setState(r.state); }}>
                <i style={{ background: COLORS[r.risk_level] }} />{r.state}<b>{pct(r.probability)}</b></button></li>))}</ol>
          </>)}
        </aside>
      </section>

      <section>
        <h2>How far to trust these numbers</h2>
        <p>“No flood recorded” in the source (IFI-Impacts) does not mean no flood occurred. Climate inputs added very little
          beyond state and season. The table compares average estimates with how often floods were recorded.</p>
        <table>
          <thead><tr><th>Period</th><th>Band</th><th>Estimated</th><th>Recorded</th><th>Cases</th></tr></thead>
          <tbody>{base.model.calibration.map((c) => (
            <tr key={c.period + c.band}><td>{c.period.replaceAll("_", " ")}</td><td>{c.band}</td>
              <td>{c.mean_predicted === null ? "n/a" : pct(c.mean_predicted)}</td>
              <td>{c.share_recorded === null ? "n/a" : pct(c.share_recorded)}</td><td>{c.rows}</td></tr>))}</tbody>
        </table>
        <p className="credit">Flood records: Saharia et al., IFI-Impacts, CC BY-NC 4.0. Climate: NASA LaRC POWER Project. Boundaries: geoBoundaries, unless replaced; not an official depiction.</p>
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<App />);
