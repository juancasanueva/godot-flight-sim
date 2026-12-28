# New York offline survey

The playable grid in [geo.gd](../geo.gd) spans 51.94 × 44.52 km. It is
independent of the world cache. The existing Cache and Online modes request
terrain outside this rectangle, stitching against the same CPU elevations.
The origin is the northwest corner of XYZ tile 1206/1540 at zoom 12; one
tile represents 7,420 m in this local approximation.

## Data

Accessed 2026-12-20. XYZ ranges are inclusive.

- [Terrain Tiles, Mapzen on AWS](https://registry.opendata.aws/terrain-tiles/):
  42 Terrarium PNGs, z12 x1203–1209 y1537–1542. See the [USGS and NOAA
  terrain credits and encoding](../../README.md#data-and-processing).
- USDA / USGS The National Map
  [USGSImageryOnly](https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer):
  672 images at z14 x4812–4839 y6148–6171 and 768 at z16 x19288–19311
  y24616–24647. The mosaics have approximately 7.25 m and 1.81 m per texel,
  respectively. The chart uses a reduced copy of the regional mosaic.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  via [OpenFreeMap](https://openfreemap.org/), planet 20261214_190122_pt,
  same 672 z14 tiles. The derived databases in this directory are available
  under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The survey for New York itself lives in [scenery/nyc/city](../city); the
scripts in this directory are the base it shares with Paris, Rio and Cape
Town. The compiler clips building parts to tile boundaries and keeps the
ground of every [landmark model](../landmarks/reserves.gd), bridge deck and
[airport grading zone](../airports/sites.gd) clear; airfields added later
are [cleared at load time](../airports/README.md#fields-added-after-the-survey). It stores 1,538,573
parts, not that many unique buildings. Where a building is mapped part by
part its outline is dropped. Heights and base offsets come from the vector
tiles; unknown heights default to 8 m. Towers of 44 m or more that are known
only by an outline get setbacks. Each part carries a finish (row house,
brick, masonry, glass, slab, loft) and its mapped colour; these are inferred
from height, footprint and neighbourhood, not surveyed. The collision index
holds the same paths as the renderer.

Parts 40 m or taller are also baked as permanent skyline meshes. Near the
camera one worker builds lower blocks, rooftop fittings, roads, route
samples and trees; only the main thread uploads them. A sudden view change
can briefly expose the underlying imagery. Car paths are decorative, not a
lane-level simulation. Near the camera each district allows up to 1,536
vehicles with 38 m and 51 m target spacing. Distant districts thin to 192
cars by 3.4 km. Generic crossings use approximate deck elevations.

| Pack | Contents |
| --- | --- |
| `blocks.res`, `south.res` | Buildings, roads, cover and collision index of the northern and southern districts; the first also holds the relief |
| `towers.res` | Permanent skyline meshes |
| `shore.res` | Signed distance to the shoreline, bulkheads, piers and lakes |
| `rails.res` | 402 km of elevated track: spans, columns and train paths |
| `trees.res` | 1,814,424 street and park trees |

The relief raster packs sixteenths of a metre above −16 m into RG, airport
grading into B and road lighting into A. Terrain is sampled every 29 m and
modified for gameplay: land at least 2.5 m, mapped water −4 m, runway
surfaces 4 m. Winding counts preserve islands and overlapping river/ocean
tags. Vegetation is inferred from land cover and dark green aerial pixels,
not a surveyed tree inventory. The bake holds the whole city in memory:
it completes within a 7 GB limit.

## Rebuild

No download is required to fly. To refresh the data from public endpoints,
use Bash, curl, Python 3 and Godot 4.8 from the project root. Keep the
scratch directory for retries. A fresh download selects the then-current
planet version, so exact results may vary. Rebuild the survey after changing
airport footprints or custom landmark reserves.

```sh
tiles=$(mktemp -d)
bash scenery/nyc/terrain/download.sh "$tiles"
godot --headless --path . -s scenery/nyc/terrain/photos.gd -- "$tiles"
godot --headless --path . -s scenery/nyc/city/bake.gd -- "$tiles"
godot --headless --path . -s scenery/nyc/city/trees.gd
godot --headless --path . --import
godot --headless --path . -s tests/nyc_terrain.gd
godot --headless --path . -s tests/nyc_city.gd
godot --headless --path . -s tests/world_stream.gd
```
