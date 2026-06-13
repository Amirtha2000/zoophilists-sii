"""Thin client over the public GBIF API (no key required).

GBIF (Global Biodiversity Information Facility) aggregates hundreds of millions of
species-occurrence records and exposes them through open web services — exactly
the kind of Spatial Information Infrastructure this portal is built on.
"""
from __future__ import annotations

import requests

from .config import GBIF_API, MAX_OCCURRENCES

_TIMEOUT = 12


def match_taxon_key(scientific_name: str) -> int | None:
    """Resolve a scientific name to a GBIF taxonKey."""
    r = requests.get(
        f"{GBIF_API}/species/match",
        params={"name": scientific_name},
        timeout=_TIMEOUT,
    )
    r.raise_for_status()
    data = r.json()
    return data.get("usageKey")


def search_occurrences(taxon_key: int, country: str | None = None,
                       limit: int = MAX_OCCURRENCES) -> list[dict]:
    """Return georeferenced occurrence records for a taxon."""
    params = {
        "taxonKey": taxon_key,
        "hasCoordinate": "true",
        "hasGeospatialIssue": "false",
        "limit": min(limit, 300),
    }
    if country:
        params["country"] = country
    r = requests.get(f"{GBIF_API}/occurrence/search", params=params, timeout=_TIMEOUT)
    r.raise_for_status()
    return r.json().get("results", [])


def to_geojson(records: list[dict]) -> dict:
    """Convert GBIF records to a GeoJSON FeatureCollection."""
    features = []
    for rec in records:
        lat, lon = rec.get("decimalLatitude"), rec.get("decimalLongitude")
        if lat is None or lon is None:
            continue
        features.append(
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [lon, lat]},
                "properties": {
                    "species": rec.get("species") or rec.get("scientificName"),
                    "date": rec.get("eventDate"),
                    "locality": rec.get("locality") or rec.get("stateProvince"),
                    "country": rec.get("country"),
                    "dataset": rec.get("datasetName"),
                    "recordedBy": rec.get("recordedBy"),
                    "basisOfRecord": rec.get("basisOfRecord"),
                },
            }
        )
    return {"type": "FeatureCollection", "features": features}
