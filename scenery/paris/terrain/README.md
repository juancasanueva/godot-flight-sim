# Paris offline survey

The [local frame](../geo.gd) covers a 51.496 km square. The origin is the
northwest corner of XYZ tile 2075/1409 at zoom 12. Each tile represents
6,437 m in this fixed-scale projection. Offline flight needs no downloads.

## Sources and processing

Downloaded 2026-12-20. Tile ranges are inclusive.

- © IGN, [Géoplateforme](https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetCapabilities&VERSION=1.0.0),
  layer `ORTHOIMAGERY.ORTHOPHOTOS`, PM tile matrix. The regional mosaic uses
  1,024 z14 tiles (x8284–8315, y5620–5651), about 6.29 m per texel. The
  central inset uses 768 z16 tiles (x33180–33211, y22532–22555), about
  1.57 m per texel. The instrument map is a reduced regional mosaic.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  via [OpenFreeMap](https://openfreemap.org/), planet 20261214_190122_pt,
  same 1,024 z14 tiles. The derived vector databases are available under
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
- [Mapzen Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/)
  ([source acknowledgements](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)):
  64 Terrarium PNGs at z12 (x2071–2078, y1405–1412).

- Individual trees © OpenStreetMap contributors, ODbL, downloaded 2026-12-22
  from the [Overpass API](https://overpass-api.de/): 215,067 mapped trees in
  the city with height and species where recorded.

The [Paris survey](survey.gd) extends the [shared compiler](../../nyc/terrain/survey.gd).
It keeps courtyards and marks which walls are free, shared with a neighbour or
fit for a chimney stack. The compiler clips buildings to
districts, indexes collisions, records streets and excludes airport and
custom model footprints. The north and south packs together hold 1,727,832
building parts, not unique buildings. The permanent skyline covers 267
districts. Nearby detail, vehicle routes and inferred vegetation use the
same worker pipeline as New York. Traffic and tree locations are approximate.
The park and woodland masks select candidate positions. The [grove bake](groves.gd)
samples the original mosaics at those same positions, picking up boulevard
strips, shaded crowns and greenery outside mapped parks that the 128 px
district previews miss. Only candidate indices are stored in `groves.res`.
Road, building, water and airfield exclusions take priority at bake and load
time. The 12,000-tree district limit and distance thinning still apply.

The [landmark reserves](../landmarks/reserves.gd) exclude both surveyed
parts of the Luxor obelisk and the slab across Notre-Dame's west façade.
Separate cutouts protect that façade and Sacré-Cœur's bell tower without
enlarging either church's main reserve or clearing neighbouring buildings.

The terrain grid has 25.14 m spacing. To put the Seine at gameplay water
level, the bake subtracts 28 m from the regional datum and tapers this
offset near the streaming boundary. Mapped riverbeds are at −4 m, using
polygon winding to retain islands. Bank slopes are limited and isolated
ponds and fountains stay in the imagery rather than cutting holes in hills.
[Airfield approaches](../airports/sites.gd) are cleared and lowered before
the runtime runway grade of 4 m is applied.

Cache and Online use the same local pack. Outside the pack, imagery comes
from IGN at z12 and z14, using separate cache keys from USGS. Terrain
and vector sources stay the same. Online mode discloses requested tile
coordinates to those services. Coverage and acquisition dates vary.

[`river.res`](river.gd) holds the mapped banks as a signed distance field, the
quay walls, lake surfaces and berths. The ground is cut along that field when it
is drawn, so the water's edge is a clean step at any distance. The
[blocks](block.gd) raise mansards, hipped roofs and [chimneys](chimneys.gd) from
the survey at load time. [`avenues.res`](avenues.gd) holds the mapped trees plus
crowns read from the central photograph where nobody mapped them, 452,190 in all;
[planes.gd](planes.gd) draws them. Façade styles and roof shapes are inferred
from height, footprint and distance to the centre.

## Rebuild

From the repository root with Bash, curl, Python 3 and Godot 4.8:

```sh
tiles=$(mktemp -d)
bash scenery/paris/terrain/download.sh "$tiles"
godot --headless --path . -s scenery/paris/terrain/photos.gd -- "$tiles"
godot --headless --path . -s scenery/paris/terrain/bake.gd -- "$tiles"
godot --headless --path . -s scenery/paris/terrain/groves.gd
curl -fsS https://overpass-api.de/api/interpreter -o "$tiles/trees.csv" --data-urlencode 'data=
[out:csv(::lat,::lon,"height","genus","species";false;",")][timeout:200];
node["natural"="tree"](48.800,2.215,48.915,2.480); out;'
godot --headless --path . -s scenery/paris/terrain/avenues.gd -- "$tiles/trees.csv"
godot --headless --path . --import
godot --headless --path . -s tests/paris_terrain.gd
godot --headless --path . -s tests/paris_blocks.gd
godot --headless --path . -s tests/paris_river.gd
godot --headless --path . -s tests/paris_stream.gd
```

Reuse the scratch directory for retries. Fresh downloads follow the latest
planet version, so counts may vary. Repeat the bake after changing airport
layouts or landmark and bridge reserves. Regenerate the groves and avenues after
either the district packs or the aerial mosaics change; the groves work offline.
The bake completes under a 7 GB memory limit.
