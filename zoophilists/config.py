"""Configuration: the species catalogue offered by the Zoophilists portal."""
from __future__ import annotations

# A curated set of charismatic species. `name` is matched to a GBIF taxonKey
# at runtime via the GBIF species API.
SPECIES_CATALOGUE = [
    {"common": "Bengal Tiger", "scientific": "Panthera tigris tigris"},
    {"common": "Asian Elephant", "scientific": "Elephas maximus"},
    {"common": "Indian Peafowl", "scientific": "Pavo cristatus"},
    {"common": "Snow Leopard", "scientific": "Panthera uncia"},
    {"common": "Indian Rhinoceros", "scientific": "Rhinoceros unicornis"},
    {"common": "Lion-tailed Macaque", "scientific": "Macaca silenus"},
    {"common": "King Cobra", "scientific": "Ophiophagus hannah"},
    {"common": "Gharial", "scientific": "Gavialis gangeticus"},
]

# Default map view (centred on the Indian subcontinent).
DEFAULT_VIEW = {"lat": 21.0, "lon": 80.0, "zoom": 5}

GBIF_API = "https://api.gbif.org/v1"
# GBIF's OGC-style occurrence-density map tiles (an SII web map service).
GBIF_DENSITY_TILES = (
    "https://api.gbif.org/v2/map/occurrence/density/{z}/{x}/{y}@1x.png"
    "?style=classic.poly&bin=hex&hexPerTile=30&taxonKey={taxonKey}"
)

MAX_OCCURRENCES = 300
