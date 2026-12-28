# Cape Town offline survey

The [local grid](../geo.gd) covers a 48.7 km square. All 576 districts ship
with the game. Terrain and tall buildings load first; nearby districts add
lower buildings, highways, traffic, lights and trees as the camera moves.
Beyond the grid, Cache reuses saved tiles and Online requests missing ones.
The external imagery is older and can differ in season, colour and detail.

## Sources and processing

Accessed 2026-12-21. All XYZ tile ranges are inclusive.

- **Contains modified Copernicus Sentinel data 2026.**
  [Sentinel-2C, 10 December](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2C_34HBH_20261210_0_L2A),
  [Copernicus terms](https://cds.climate.copernicus.eu/licences/ec-sentinel).
  A single 34HBH granule (0.048% reported cloud cover) covers the region.
  The bake resamples the 10 m true-colour raster from UTM 34S to a
  6144² Mercator mosaic and makes a 1536² chart. No finer inset is used.
- [Mapzen Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/),
  Terrarium z12 x2256–2261 y2456–2461, about 31.7 m per sample. See the
  [USGS and NOAA credits](../../README.md#data-and-processing).
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  via [OpenFreeMap](https://openfreemap.org/), planet 20261214_190122_pt,
  z14 x9024–9047 y9824–9847. The derived databases in this directory are
  available under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
- Online only: [EOxCloudless](https://cloudless.eox.at) by EOX IT Services
  GmbH (Contains modified Copernicus Sentinel data 2016), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  The game samples layer `s2cloudless_3857` at zooms 12 and 14, with terrain
  shading and atmospheric effects. These JPEGs are not part of the pack.

The pack holds 713,035 building parts and 106,813 road paths before terminal
clearance. About 248,000 parts are mapped and pass through the
[shared compiler](../../nyc/terrain/README.md). **The rest are not surveyed.**
OpenStreetMap has the streets of the Cape Flats and many suburbs, but few of
their houses. The bake lines those streets with plausible plots, inside mapped
residential areas or dense grids of minor roads, wherever no building, road,
school, park, water or other land use is mapped. Seeds make it repeatable.

These are clipped records, not unique buildings or streets. The 258 building parts at least
40 m tall form the persistent skyline in 15 districts. Unknown, nonpositive
or implausible heights above 300 m default to 8 m. Coverage varies and
many roofs lack measured heights. Traffic follows sampled paths, not lanes.
Generic bridge decks use approximate clearance. The Foreshore flyovers
reserve their own space using the [landmark paths](../landmarks/reserves.gd).

The [ground shader](ground.gdshader) adds sandstone beds, gullies, fynbos,
beaches and suburban plots by slope, height and image colour. Its detail is
procedural. Facades use painted plaster, brick, tile and corrugated iron, with
bright terraces near 18.414, −33.9205 for the Bo-Kaap. Colours are not mapped
to individual buildings.

Ocean and docks are cut to −4 m, while lakes and pools remain photographs
at local terrain height. This avoids deep pits at Table Mountain reservoirs.
Land starts at 2.5 m. The bake grades the airport approaches, landmark
foundations and cableway crest. This also removes Newlands Stadium from the
relief, where its roofs had been recorded as a 20 m hill. Tree placement uses mapped cover plus the
satellite image, excluding sand, exposed high ground and obstructed sites.
Gardens and the UCT terraces add trees of their own. The bake drops roots more than a metre above the visible terrain triangles.
Airfields added after the survey are
[graded and cleared at load time](../airports/README.md#fields-added-after-the-survey).

## Rebuild

No download is needed to fly. To refresh, use Godot 4.8, Bash, curl, Python 3,
sha256sum and the libvips CLI. Allow about 1 GB of scratch space. Keep the
tile directory for retries. Fresh downloads use the current OpenFreeMap
planet. Repeat the bake after changing landmark reserves or airport grading.

```sh
tiles=$(mktemp -d)
bash scenery/cape/terrain/download.sh "$tiles"
godot --headless --path . -s scenery/cape/terrain/photos.gd -- "$tiles"
godot --headless --path . -s scenery/cape/terrain/bake.gd -- "$tiles"
godot --headless --path . --import
godot --headless --path . -s tests/cape_terrain.gd
godot --headless --path . -s tests/cape_geo.gd
```
