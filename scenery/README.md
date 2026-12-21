# San Francisco Bay scenery

Base rasters and [high-resolution aerial insets](terrain/README.md) are included locally. No network, token, or external database is
needed at runtime. The original grid covers about 38.6 × 38.6 km, plus the [southern extension](airport/README.md) to SFO. The origin is the
Golden Gate Bridge midpoint (37.8199° N, 122.4783° W); +X is east, +Z south,
and +Y up, in meters. Approximate bounds: X −11.3 to +27.3 km, Z −19.6 to +34.5 km.

The [offline region](region/README.md) adds aerial pages, buildings, streets,
traffic, lighting and vegetation around the original detailed areas.

## Data and processing

All tile indices below are inclusive, XYZ Web Mercator, arranged west to east
and north to south, without labels. Accessed 2026-12-16.

- [Terrain Tiles, Mapzen on AWS](https://registry.opendata.aws/terrain-tiles/):
  [attribution and source terms](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).
  United States 3DEP (formerly NED) and global GMTED2010 and SRTM terrain data
  courtesy of the U.S. Geological Survey. Global ETOPO1 terrain data:
  U.S. National Oceanic and Atmospheric Administration.
  `relief.png` is a mosaic of 25 Terrarium tiles from
  `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/{x}/{y}.png`,
  x=653–657, y=1580–1584. Original elevation is R×256 + G + B/256 − 32768 m.
  Clamp to [−16, 1000] m, add 16, multiply by 16, round, and store the high
  and low bytes in red and green. Import losslessly without color conversion
  or mipmaps. Samples are approximately 30.19 m apart at the bridge.
  `relief/gate.png` uses the same URL pattern at zoom 15, x=5230–5238,
  y=12650–12671. The 198 tiles (2304 × 5632 samples) use identical packing.
  Sample spacing is 3.77 m, not a claim about survey accuracy. To regenerate
  `SUBMERGED` in `relief/tiles.gd`, list the zero-based columns in each row
  whose entire 256² tile plus a 12-pixel margin within the mosaic is below
  −3 m. These submerged tiles skip the finest grids and cast no shadows.
- USDA, USGS The National Map: Orthoimagery.
  [USGSImageryOnly](https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer)
  (service refreshed June 2024; [NAIP imagery metadata](https://catalog.data.gov/dataset/national-agriculture-imagery-program-naip-imagery)).
  Source: `https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/{zoom}/{y}/{x}`.
  `bay.jpg`: zoom 14, x=2612–2631, y=6320–6339, resized from 5120² to 4096².
  `city.jpg`: zoom 15, x=5231–5246, y=12656–12671, 4096². Both are recompressed
  JPEG mosaics. The ground shader blends the inset across its edges.

## Terrain detail

The Gate inset spans the Marin cliffs and the Presidio. The ground and
shoreline shaders share `relief/height.gdshaderinc`. The collision sampler
in `bay.gd` uses the same bilinear heights and smooth 150 m blend at the
inset edges. Flight clearance and placement always use the source data,
not the camera-dependent mesh.

On a low pass, the closest grid uses **1.89 m** spacing along the Gate
corridor and **7.55 m** around downtown and the Bay Bridge. This refines
the rendered mesh, not the survey: intermediate vertices sample the same
bilinear elevations, with small procedural rock offsets on dry slopes.
The source DEM, aerial photos and flight clearance are unchanged.

Half-sized patches limit the finest grid to 256 × 256 quads per draw.
As distance grows, alternate rows and columns slide into the next grid
before swapping meshes, up to 120.76 m spacing. Shadow passes follow the
flight camera's grid. The material
projects tilted rock strata on steep slopes and darkens wet stone near
the water. Check heights, shadows and grid transitions with
`godot --headless --path . -s tests/relief.gd` after import.

## World streaming

The optional streamer leaves all 35 bundled zoom-12 tiles intact. It requests
[Mapzen Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/)
([source acknowledgements](https://github.com/tilezen/joerd/blob/master/docs/attribution.md))
at zoom 12 and [OpenFreeMap](https://openfreemap.org/) vector tiles at zoom 14.
© [OpenMapTiles](https://openmaptiles.org/), data from
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL).
Ground photos come from [EOxCloudless in Rio](rio/terrain/README.md),
[IGN in Paris](paris/terrain/README.md) or, in the US, [USGS The National Map, USGSImageryOnly](https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer)
at zoom 12 with zoom-14 detail near the aircraft and camera. Imagery coverage
and survey dates vary. Online mode shares nearby tile
coordinates with these services, including those near a detached camera.

A single worker builds triangle grids and simplified roads and buildings,
and decodes photos separately. Ground stays flyable with procedural colors
when photos are missing. Window patterns, lighting and roof finishes are
generated from each building's dimensions and position, not façade photos.
Nearby trees use mapped woodland and parks, supplemented by green areas in
detail photographs. The vector tile supplies exclusions for buildings, roads,
water and airfields. Coverage depends on map completeness; individual trees
are estimates. Fewer crowns are drawn at a distance.

Streetlights and animated cars follow the rendered road segments. Lamp pools
brighten at dusk and reflect on wet pavement. Traffic is simulated locally,
not a live feed. Both modes use the same cached tile formats and sources.

Loaded neighbours share border samples, with the local relief taking priority.
Flight and ground impacts sample the same triangles. At Balanced quality,
the elevation window stays at 7 × 7 tiles per viewpoint. **Scenery draw
distance** changes the window for imagery and vector detail from 5 × 5
tiles on Normal to 7 × 7, 11 × 11 or 15 × 15 on Extended, Far or Extreme.
Local coverage and duplicates are excluded. Late responses outside the window do not
spawn geometry or paint other tiles. Three concurrent requests (at most
two for imagery), 12-second timeouts and a 30-second
retry delay bound network work. The oldest files in `user://world-v1` are
evicted at 256 MiB or 4,096 tiles. Close the game before clearing this folder.

Ground without a loaded tile is not safe to enter; the aircraft waits for
elevation. Detail can arrive later. Streamed buildings have no collision,
inland water is not mapped separately, and the ocean covers negative elevations.
Long flights accrue projection scale error and floating-point jitter.
There is no wrapping at the Mercator limits. The ceiling stays at 5,800 m.

## Limits

The projection uses a constant scale at the bridge, not geodesic distances.
The coast is the DEM's zero crossing; the photographed tide, survey dates and
terrain may disagree. Narrow piers and small islands may disappear. Streets
are visible in the imagery. [Building geometry](buildings/README.md) comes
from historical DataSF footprints with LiDAR-derived median heights and
custom landmarks. Facades and roof details are artistic approximations.
Only the terrain contributes to `height_at`, which returns sea level over
water and beyond loaded coverage; local structures use their own collision outlines.
