/* Zoophilists — Leaflet client over GBIF + OGC density tiles. */

let map, occLayer, densityLayer, CONFIG;

async function boot() {
  CONFIG = await (await fetch("/api/config")).json();

  map = L.map("map", { zoomControl: true }).setView(
    [CONFIG.view.lat, CONFIG.view.lon], CONFIG.view.zoom
  );

  // OGC / open basemap
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "© OpenStreetMap", maxZoom: 18,
  }).addTo(map);

  occLayer = L.layerGroup().addTo(map);

  // species dropdown
  const sel = document.getElementById("species");
  CONFIG.species.forEach((s) => {
    const o = document.createElement("option");
    o.value = s.scientific;
    o.textContent = s.common;
    sel.appendChild(o);
  });

  sel.addEventListener("change", loadSpecies);
  document.getElementById("country").addEventListener("change", loadSpecies);
  document.getElementById("density").addEventListener("change", toggleDensity);

  loadSpecies();
}

function setDensity(taxonKey) {
  if (densityLayer) map.removeLayer(densityLayer);
  const url = CONFIG.densityTiles.replace("{taxonKey}", taxonKey);
  densityLayer = L.tileLayer(url, {
    attribution: "GBIF occurrence density (OGC tiles)", opacity: 0.85,
  });
  if (document.getElementById("density").checked) densityLayer.addTo(map);
}

function toggleDensity(e) {
  if (!densityLayer) return;
  if (e.target.checked) densityLayer.addTo(map);
  else map.removeLayer(densityLayer);
}

async function loadSpecies() {
  const scientific = document.getElementById("species").value;
  const country = document.getElementById("country").value;
  const status = document.getElementById("status");
  status.textContent = "Querying GBIF…";

  const url = `/api/occurrences?scientific=${encodeURIComponent(scientific)}` +
              (country ? `&country=${country}` : "");
  const fc = await (await fetch(url)).json();

  occLayer.clearLayers();
  const pts = [];
  (fc.features || []).forEach((f) => {
    const [lon, lat] = f.geometry.coordinates;
    const p = f.properties;
    const m = L.circleMarker([lat, lon], {
      radius: 6, color: "#5fd39a", weight: 1,
      fillColor: "#5fd39a", fillOpacity: 0.55,
    }).bindPopup(
      `<b class="sighting-sp">${p.species || "Unknown"}</b><br/>` +
      `${p.date ? p.date.slice(0, 10) + "<br/>" : ""}` +
      `${p.locality ? p.locality + ", " : ""}${p.country || ""}<br/>` +
      `<small>${p.dataset || p.basisOfRecord || ""}</small>`
    );
    occLayer.addLayer(m);
    pts.push([lat, lon]);
  });

  if (pts.length) map.fitBounds(pts, { padding: [40, 40], maxZoom: 7 });
  if (fc.taxonKey) setDensity(fc.taxonKey);

  renderStats(fc, document.getElementById("species")
    .selectedOptions[0].textContent);
  status.textContent = fc.offline
    ? "⚠ GBIF offline — showing sample data"
    : `✓ ${fc.features.length} sightings loaded`;
}

function renderStats(fc, commonName) {
  const feats = fc.features || [];
  const countries = new Set(feats.map((f) => f.properties.country).filter(Boolean));
  const years = feats.map((f) => f.properties.date)
    .filter(Boolean).map((d) => +d.slice(0, 4));
  const span = years.length ? `${Math.min(...years)}–${Math.max(...years)}` : "—";
  document.getElementById("stats").innerHTML =
    `<div class="big">${feats.length}</div>` +
    `recorded sightings of <b>${commonName}</b><br/>` +
    `across <b>${countries.size || "—"}</b> countries · years <b>${span}</b>`;
}

boot();
