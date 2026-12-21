# Rio de Janeiro offline survey

The [playable grid](../geo.gd) covers a 54.07 km square at the local scale.
All 576 districts ship with the game. Beyond the grid, Cache and Online
stitch terrain, streets, buildings and mapped vegetation to the same edge
samples. Online requests base and detail tiles from the 2016 EOxCloudless
satellite mosaic; Cache only reuses saved tiles. Scenery dates and colors
can change across the boundary. Missing tiles use procedural ground colors. No network access is needed for the built-in region.

## Survey and limits

- **Contains modified Copernicus Sentinel data 2026.**
  [Sentinel-2B](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_23KPQ_20260904_0_L2A),
  4 September, true color at 10 m, [Copernicus terms](https://cds.climate.copernicus.eu/licences/ec-sentinel).
  One granule in UTM 23S covers the whole rectangle. The bake reprojects
  it to a 6144² Mercator mosaic and makes a 1536² chart. Unlike Paris and
  New York there is no finer photographic inset.
- Online: [EOxCloudless](https://cloudless.eox.at) by EOX IT Services GmbH
  (Contains modified Copernicus Sentinel data 2016), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  The game samples [WMTS](https://tiles.maps.eox.at/wmts/1.0.0/WMTSCapabilities.xml)
  layer `s2cloudless_3857` at zooms 12 and 14, with terrain shading and atmospheric effects.
  These JPEGs are not part of the shipped survey.
- [Mapzen Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/),
  Terrarium z12 x1553–1558 y2313–2318. See the [USGS and NOAA credits](../../README.md#data-and-processing).
  Each sample spans about 35 m. The bake cuts mapped water to −4 m, raises
  dry land to at least 2.5 m, grades airport approaches and restores the
  narrow summits erased by averaging across steep slopes. Gameplay targets
  are 710 m for [Corcovado](https://tremdocorcovado.rio/institucional/historia)
  and approximately 390 m at the Sugarloaf cable station.
- `peaks.json` holds mapped summits from OpenStreetMap. `peaks.gd` restores
  them and sculpts Sugarloaf, Corcovado, Pedra da Gávea and Dois Irmãos on a
  6 m grid. The walls follow the known shape of each dome, not a survey.
- `favelas.json` holds 70 outlines from OpenStreetMap, found through
  [Nominatim](https://nominatim.org/). The four names that end in an asterisk
  (Santa Marta, Cantagalo, São Carlos and Turano) have no mapped outline and
  use an approximate ellipse.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  via [OpenFreeMap](https://openfreemap.org/), planet 20261214_190122_pt,
  z14 x6212–6235 y9252–9275. The derived databases in this directory are
  available under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

Accessed 2026-12-21. Tile ranges are inclusive. The [shared compiler](../../nyc/terrain/README.md)
retains 877,706 building parts and about 106,000 road paths, not unique
structures or streets. **About four fifths of the buildings are invented.** The
map has few footprints north and west of the centre and almost none in the
favelas, so [`infill.gd`](infill.gd) fills the vacant plots: brick houses packed
inside the favela outlines, row houses and apartments along the streets, and
sheds in industrial areas. Their positions, sizes and finishes are plausible,
not surveyed. Mapped buildings keep their footprints; those of unknown height
get a plausible one for their district. Generated plots stay clear of streets,
beaches, airports, landmarks and the trees in the satellite photo.
Buildings at least 30 m tall form the persistent skyline in 267 districts.
Traffic follows sampled road paths, not individual lanes. Trees combine
land cover and satellite color, excluding airport and landmark footprints.
Rio's [canopy overlay](groves.gd) checks the original mosaic against the
shoreline to keep sand clear and recover green patches missed by the small
district previews. It never plants on blocked survey points. Dense forests
can use all 128 × 128 candidates per district instead of stopping at 12,000.

[`block.gd`](block.gd) allows 380,000 vertices per district for walls, three
times the shared default, so every solid building is also drawn. An odd eighth
of a metre in a building's height tells the facade shader to use brick and slab.

## Rebuild

The bake peaks at about 1 GB of memory. Keep large images out of the survey
objects: there is one for each of the 576 districts, all alive until the end.

Run from the project root with Godot 4.8, Bash, curl, Python 3, sha256sum
and the libvips CLI. Allow roughly 1 GB of scratch space. A fresh download
uses the current OpenFreeMap planet; keep the scratch directory to retry.
Import the Blender kit before baking. The terrain is cut below the exported
bridge and ramp lanes. Rebuild after changing deck paths, landmark reserves
or airfield footprints. To refresh just the canopy, run `groves.gd` with
the shipped `region.jpg` and `blocks.res`; no download is needed.

```sh
tiles=$(mktemp -d)
bash scenery/rio/terrain/download.sh "$tiles"
godot --headless --path . -s scenery/rio/terrain/photos.gd -- "$tiles"
godot --headless --path . -s scenery/rio/terrain/bake.gd -- "$tiles"
godot --headless --path . -s scenery/rio/terrain/groves.gd
godot --headless --path . --import
godot --headless --path . -s tests/rio_canopy.gd
godot --headless --path . -s tests/rio_coast.gd
godot --headless --path . -s tests/rio_terrain.gd
godot --headless --path . -s tests/rio_city.gd
godot --headless --path . -s tests/rio_shore.gd
godot --headless --path . -s tests/rio_stream.gd
godot --headless --path . -s tests/rio_deck_clearance.gd
```
