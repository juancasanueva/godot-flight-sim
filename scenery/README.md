# San Francisco Bay scenery

Base rasters and [high-resolution aerial insets](terrain/README.md) are included locally. No network, token, or external database is
needed at runtime. The scenery covers about 38.6 × 38.6 km. The origin is the
Golden Gate Bridge midpoint (37.8199° N, 122.4783° W); +X is east, +Z south,
and +Y up, in meters. Approximate bounds: X −11.3 to +27.3 km, Z −19.6 to +19.0 km.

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
- USDA, USGS The National Map: Orthoimagery.
  [USGSImageryOnly](https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer)
  (service refreshed June 2024; [NAIP imagery metadata](https://catalog.data.gov/dataset/national-agriculture-imagery-program-naip-imagery)).
  Source: `https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/{zoom}/{y}/{x}`.
  `bay.jpg`: zoom 14, x=2612–2631, y=6320–6339, resized from 5120² to 4096².
  `city.jpg`: zoom 15, x=5231–5246, y=12656–12671, 4096². Both are recompressed
  JPEG mosaics. The ground shader blends the inset across its edges.

## Limits

The projection uses a constant scale at the bridge, not geodesic distances.
The coast is the DEM's zero crossing; the photographed tide, survey dates and
terrain may disagree. Narrow piers and small islands may disappear. Streets
are visible in the imagery. [Building geometry](buildings/README.md) comes
from historical DataSF footprints with LiDAR-derived median heights and
custom landmarks. Facades and roof details are artistic approximations.
Only the terrain contributes to `height_at`, which returns sea level over
water and beyond the map; structures use their own collision outlines.
