import { useEffect, useRef, useState } from "react";
import maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";

export const COLORS = { Low: "#e6dcc0", Moderate: "#e3b45f", High: "#d4713a", Critical: "#a8322a", none: "#c9c9c3" };

function boundsOf(features) {
  const b = new maplibregl.LngLatBounds();
  const walk = (c) => (typeof c[0] === "number" ? b.extend(c) : c.forEach(walk));
  features.forEach((f) => walk(f.geometry.coordinates));
  return b;
}

export default function MapView({ geo, country, state, risk, onCountry, onState }) {
  const box = useRef(), map = useRef(), handlers = useRef({});
  const [ready, setReady] = useState(false);
  handlers.current = { onCountry, onState };

  useEffect(() => {
    const m = new maplibregl.Map({
      container: box.current, center: [90, 30], zoom: 2,
      style: { version: 8, sources: {}, layers: [{ id: "bg", type: "background", paint: { "background-color": "#eef0e6" } }] },
    });
    map.current = m;
    m.addControl(new maplibregl.NavigationControl());
    m.on("load", () => {
      const empty = { type: "FeatureCollection", features: [] };
      for (const id of ["asia", "india"]) {
        m.addSource(id, { type: "geojson", data: empty });
        m.addLayer({ id, type: "fill", source: id, paint: { "fill-color": ["coalesce", ["get", "color"], COLORS.none] } });
        m.addLayer({ id: `${id}-line`, type: "line", source: id, paint: { "line-color": "#f4f4ec", "line-width": 1 } });
        m.addLayer({ id: `${id}-pick`, type: "line", source: id, filter: ["==", "name", ""], paint: { "line-color": "#24432f", "line-width": 3 } });
      }
      m.on("click", "asia", (e) => handlers.current.onCountry(e.features[0].properties.iso3));
      m.on("click", "india", (e) => {
        handlers.current.onCountry("IND");
        handlers.current.onState(e.features[0].properties.state || "");
      });
      setReady(true);
    });
    return () => m.remove();
  }, []);

  useEffect(() => {
    if (!ready || !geo) return;
    const m = map.current;
    m.getSource("asia").setData(geo.asia);
    m.getSource("india").setData({ ...geo.india, features: geo.india.features.map((f) => ({
      ...f, properties: { ...f.properties, color: COLORS[risk[f.properties.state]?.risk_level] || COLORS.none } })) });
  }, [ready, geo, risk]);

  useEffect(() => {
    if (!ready || !geo) return;
    const m = map.current;
    m.setFilter("asia-pick", ["==", ["get", "iso3"], country]);
    m.setFilter("india-pick", ["==", ["get", "name"], state]);
    let chosen = geo.asia.features.filter((f) => f.properties.iso3 === country);
    if (state) chosen = geo.india.features.filter((f) => f.properties.state === state);
    else if (country === "IND") chosen = geo.india.features;
    if (chosen.length) m.fitBounds(boundsOf(chosen), { padding: 30, duration: 600 });
    else if (!country) m.easeTo({ center: [90, 30], zoom: 2 });
  }, [ready, geo, country, state]);

  return <div ref={box} className="map" role="img" aria-label="Map of Asia showing flood-record risk" />;
}
