# Golden Gate and downtown detail

These are offline USGS zoom-16 aerial insets (approximately 1.89 m per texel
at the bridge, versus 3.77 m for the city and 9.43 m for the outer bay).
They use the [same frame and DEM](../README.md) as the rest of the landscape.
Detail normals, vegetation and shore shading do not change terrain heights.

**Credit:** USDA, USGS The National Map: Orthoimagery. Data refreshed June 2024.
[USGSImageryOnly](https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer)
tiles retrieved 2026-12-16, path `tile/16/{y}/{x}`. Inclusive Web Mercator
tile ranges, west to east and north to south, without labels:

| Image | X | Y | Offset from bay corner in zoom-16 tiles |
| --- | --- | --- | --- |
| marin.jpg | 10460–10475 | 25308–25319 | 12, 28 |
| presidio.jpg | 10464–10479 | 25322–25333 | 16, 42 |
| downtown.jpg | 10480–10491 | 25322–25333 | 32, 42 |

Each image is a mosaic of the original 256 × 256 tiles with a light unsharp
mask, encoded as JPEG at quality 91, then imported with GPU compression and
mipmaps. The shader blends back to the wider imagery at the edges.

- `groves.png`: Marin above Presidio, each reduced to 512 × 384 cells. Dark
  vegetation (G < 0.346, G > 1.03 R, B < 0.79 G in normalized sRGB) gets a
  canopy value of min(1, (0.37 − G) × 8). One jittered tree per nonzero cell
  above 6 m, not a survey of individual trees. Trees are visual only.
- `micro.png`: original seamless synthetic height field made from periodic
  fractal noise and two anisotropic ridged layers. Red and green hold the
  centered horizontal slopes; blue holds relative elevation. The shader
  samples this at two scales to vary the color and shading of grass, cliff
  faces, sand and foliage without repeating the aerial imagery.

Run `godot --headless --path . --script tests/terrain.gd` after import to
check the insets and tree batches. For visual checks, fly low over the north
bridge approach, the Presidio and the downtown waterfront.
