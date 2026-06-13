# 🐾 Zoophilists — a Wildlife Sightings Map on open SII

**An interactive map for animal lovers, built entirely on open *Spatial
Information Infrastructure*: live species-occurrence data from GBIF and OGC web
map tiles.**

Pick a species, pick a region, and the map fills with real, georeferenced
sightings — each point a verifiable record from the global biodiversity network —
over a GBIF occurrence-**density** layer served as standard OGC map tiles.

<p align="center">
  <img src="assets/screenshot.png" width="88%" alt="Zoophilists wildlife sightings map">
</p>

---

## Why "SII"?

A **Spatial Information Infrastructure** is the idea that geospatial data should
flow through *open, standard services* so that producers and consumers stay
loosely coupled. This project is a working consumer of that idea:

| Layer | Service | Standard |
|-------|---------|----------|
| Sightings (points) | [GBIF Occurrence API](https://www.gbif.org/developer/occurrence) → GeoJSON | REST / GeoJSON |
| Occurrence **density** | GBIF map tiles | OGC-style web map tiles |
| Basemap | OpenStreetMap | XYZ tiles |
| *(your own data)* | **GeoServer WMS / WFS** | OGC WMS 1.3.0 / WFS 2.0.0 |

The last row is the producer side — see [`docs/geoserver-setup.md`](docs/geoserver-setup.md)
for standing up your own WMS/WFS and wiring it into the map.

## Features

- 🔎 **Species & region filters** — eight charismatic species; worldwide or by country.
- 🗺️ **Live sightings** — up to 300 georeferenced GBIF records, clickable for
  date, locality, dataset and recorder.
- 🟢 **Density layer** — GBIF's hexbin occurrence-density tiles toggle on/off.
- 📊 **Live stats** — sighting count, countries covered and year span.
- 📡 **Resilient** — if GBIF is unreachable the Flask backend serves a bundled
  sample, so the map always works (great for offline demos).

## Architecture

```
Browser (Leaflet)                Flask backend                 Open SII
┌────────────────────┐          ┌────────────────────┐        ┌──────────────┐
│ species/region UI  │  /api/   │ proxy + normalise  │  HTTP  │ GBIF API     │
│ occurrence markers │ ───────▶ │ GBIF → GeoJSON      │ ─────▶ │ (occurrences)│
│ density tile layer │          │ (CORS-free, cached  │        │ GBIF map     │
│ stats panel        │          │  fallback sample)   │        │ tiles (OGC)  │
└────────────────────┘          └────────────────────┘        └──────────────┘
```

## Run it

```bash
pip install -r requirements.txt
python app.py          # → http://localhost:5001
```

Open the page, choose a species (e.g. **Bengal Tiger**) and a region — the map
queries GBIF live and plots the sightings.

## Repository layout

```
zoophilists-sii/
├── app.py                       # Flask: serves UI + /api/occurrences (GBIF proxy)
├── zoophilists/
│   ├── config.py                # species catalogue, default view, tile templates
│   └── gbif.py                  # GBIF client: taxon match, occurrence search, GeoJSON
├── static/                      # index.html · app.js (Leaflet) · style.css
├── docs/geoserver-setup.md      # publish your own WMS/WFS (the producer side of SII)
├── data/sample_occurrences.geojson   # offline fallback
└── assets/screenshot.png
```

## Tech stack

`Python` · `Flask` · `Leaflet` · `GBIF API` · `OGC web map tiles` · `GeoServer (WMS/WFS)`

---

*Part of my portfolio — a modern take on "Website for Zoophilists using SII",
built on real open biodiversity infrastructure.*
