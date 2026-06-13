"""Zoophilists — Flask backend.

Serves the Leaflet front-end and proxies the public GBIF occurrence service
(avoids browser CORS and lets us normalise records to GeoJSON). If GBIF is
unreachable, it falls back to a bundled sample so the map always works.

    python app.py    # http://localhost:5000
"""
from __future__ import annotations

import json
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from zoophilists import gbif
from zoophilists.config import (
    DEFAULT_VIEW,
    GBIF_DENSITY_TILES,
    SPECIES_CATALOGUE,
)

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
SAMPLE = ROOT / "data" / "sample_occurrences.geojson"

app = Flask(__name__, static_folder=None)


@app.route("/")
def index():
    return send_from_directory(STATIC, "index.html")


@app.route("/static/<path:filename>")
def static_files(filename):
    return send_from_directory(STATIC, filename)


@app.route("/api/config")
def api_config():
    """Front-end bootstrap: species list, default view, density-tile template."""
    return jsonify(
        {
            "species": SPECIES_CATALOGUE,
            "view": DEFAULT_VIEW,
            "densityTiles": GBIF_DENSITY_TILES,
        }
    )


@app.route("/api/occurrences")
def api_occurrences():
    """Proxy GBIF occurrence search → GeoJSON. ?scientific=...&country=IN"""
    scientific = request.args.get("scientific", "")
    country = request.args.get("country") or None
    try:
        taxon_key = gbif.match_taxon_key(scientific)
        if not taxon_key:
            return jsonify({"type": "FeatureCollection", "features": [],
                            "error": "species not found"})
        records = gbif.search_occurrences(taxon_key, country=country)
        fc = gbif.to_geojson(records)
        fc["taxonKey"] = taxon_key
        return jsonify(fc)
    except Exception as exc:  # noqa: BLE001 — network/offline fallback
        app.logger.warning("GBIF unavailable (%s); serving sample.", exc)
        fc = json.loads(SAMPLE.read_text()) if SAMPLE.exists() else {
            "type": "FeatureCollection", "features": []}
        fc["offline"] = True
        return jsonify(fc)


if __name__ == "__main__":
    import os

    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5001)), debug=True)
