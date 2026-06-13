# Publishing your own layers with GeoServer (the SII angle)

This portal consumes **public** spatial services (GBIF). A full **Spatial
Information Infrastructure (SII)** also means *publishing* your own data through
the same open OGC standards — so anyone can consume it. Here's how to stand up
your own **WMS/WFS** with [GeoServer](https://geoserver.org) and plug it into
this app.

## 1. Run GeoServer

```bash
docker run -p 8080:8080 docker.osgeo.org/geoserver:2.25.x
# admin console → http://localhost:8080/geoserver  (admin / geoserver)
```

## 2. Publish a layer

1. **Create a workspace** — e.g. `zoophilists` (namespace URI `http://zoophilists.org`).
2. **Add a store** — point it at a Shapefile/GeoPackage/PostGIS table of, say,
   protected-area boundaries or your own sightings.
3. **Publish the layer** — set the SRS (`EPSG:4326`), compute the bounding box,
   pick a style (SLD).

GeoServer now exposes standard OGC endpoints:

| Service | Example request |
|---------|-----------------|
| **WMS** (rendered map tiles) | `…/geoserver/zoophilists/wms?service=WMS&version=1.3.0&request=GetMap&layers=zoophilists:reserves&bbox=…&width=512&height=512&srs=EPSG:4326&format=image/png` |
| **WFS** (raw vector features) | `…/geoserver/zoophilists/wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=zoophilists:reserves&outputFormat=application/json` |
| **GetCapabilities** (the SII metadata) | `…/geoserver/wms?service=WMS&request=GetCapabilities` |

## 3. Wire it into this app

**WMS** as a Leaflet overlay (add to `static/app.js`):

```js
L.tileLayer.wms("http://localhost:8080/geoserver/zoophilists/wms", {
  layers: "zoophilists:reserves",
  format: "image/png",
  transparent: true,
  attribution: "Reserves — local GeoServer WMS",
}).addTo(map);
```

**WFS** as live GeoJSON:

```js
const url = "http://localhost:8080/geoserver/zoophilists/wfs" +
  "?service=WFS&version=2.0.0&request=GetFeature" +
  "&typeNames=zoophilists:reserves&outputFormat=application/json&srsName=EPSG:4326";
const fc = await (await fetch(url)).json();
L.geoJSON(fc).addTo(map);
```

That's the essence of an SII: **standard services, standard formats, loosely
coupled producers and consumers.** This portal is a consumer; GeoServer makes you
a producer too.
