# Bay landscape detail

These are offline USGS zoom-16 aerials (approximately 1.89 m per texel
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

- `groves.png`: 864 × 2112 cells across the relief inset. The base and
  city imagery, overlaid with the Marin and Presidio mosaics, are sampled
  at 96 cells per zoom-15 tile (~10 m). Dark vegetation (G < 89,
  G > 1.03 R, B < 0.79 G in 8-bit sRGB) gets a canopy value of
  min(255, (95 − G) × 8). One jittered tree per nonzero cell above 6 m.
  Cypress, pine and eucalyptus stands are inferred, not a survey of
  individual trees. Trees are visual only.
- `micro.png`: original seamless synthetic height field made from periodic
  fractal noise and two anisotropic ridged layers. Red and green hold the
  centered horizontal slopes; blue holds relative elevation. The shader
  samples this at several scales to vary the color and shading of grass, cliff
  faces, sand and foliage without repeating the aerial imagery.

Run `godot --headless --path . --script tests/terrain.gd` after import to
check the insets and tree batches. For visual checks, fly low over the north
bridge approach, the Presidio and the downtown waterfront.

## Freeway clearance

Downtown and SFO use elevated decks, not draped streets. `freeways.gd`
keeps the traced heights as a minimum, checks across each deck against
the Bay relief and its coarser triangle grids, then spreads climbs along
both approaches at a maximum 7% grade. Traffic, signs and piers follow
that same profile. The two SFO junctions tilt together from the overpass.

Run `godot --headless --path . -s tests/freeway_clearance.gd` to sample
the top triangles, traffic paths and junction boxes against the terrain.

## Coastal relief, forests and parks

Fly north from Ocean Beach past Golden Gate Park’s two windmills, Lincoln
Park, the Presidio and the Marin cliffs. The same 3.77 m elevation grid
now extends into southern Marin and down past Twin Peaks. It covers this
corridor, not the entire Bay. Outside the inset the base DEM still applies.

- `../relief/gate.png`: 198 [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/)
  from the public Terrarium archive, zoom 15, x=5230–5238, y=12650–12671,
  retrieved 2026-12-16. The original 90 tiles are unchanged. The additional
  108 use the [same encoding and source credits](../README.md): USGS 3DEP,
  GMTED2010, SRTM and NOAA ETOPO1. See [attribution terms](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).
  The grid, placement, flight clearance, shoreline and traffic share this
  single inset and 150 m edge blend.
- `turf.png`: a mask aligned to the Presidio aerial, at half its resolution.
  Red selects mown lawns and fairways by color within traced park and golf
  boundaries. Green and blue mark illustrative putting greens and bunkers.
  The flag sites in `parks.gd` use the original aerial's pixel coordinates.
  The holes and windmills are artistic details, not surveyed geometry.
- Faceted rock clusters sample steep coastal slopes. The Pacific beaches
  use finer sand ripples and a wet tideline. Balanced and Ultra add a
  drifting residual foam layer to the incoming breakers.

Run `godot --headless -s tests/landscape.gd` after import for north/south
elevation samples, tree populations, outcrops and park landmarks.

## Local streaming

The **343** JPEGs in `cache/`, the three northern insets above,
the two [waterfront mosaics](../waterfront/README.md) and the
[SFO inset](../airport/README.md) together cover land across the fixed Bay,
including Oakland, the peninsula and the southern edge. Source: USDA / USGS
The National Map Orthoimagery, same service as above. The original 36 pages
were retrieved 2026-12-16; the remaining 307 on 2026-12-19.

Each `x_y.jpg` is a 4 × 4 mosaic starting at zoom-16 tile
(10448 + x, 25280 + y), ordered west to east and north to south. The
1024 × 1024 pages retain the source pixel spacing (~1.89 m), JPEG quality
92, GPU compression and mipmaps. Some rows overlap to meet the existing
photos. Open water does not need its own pages. The service returned
31 PNG tiles at survey edges; their transparent pixels lie over submerged
terrain in this bake.

The nearest page loads first, at most one per frame. On Normal, Performance retains
two pages, Balanced up to four and Ultra up to eight, with centre search
radii of 2.0, 3.5 and 4.8 km. Longer draw distances multiply those radii and
scale page capacity with area, up to 72 pages on Ultra at Extreme. Pages
beyond the first eight share a texture array. Photos blend back to the wider mosaics
between 63% and 95% of that distance and at tile borders. The zoom-16
pages and northern mosaics favour about a third of a mip more detail
while retaining anisotropic filtering. This makes more of the existing
photo resolution visible, not new survey data. Page slots are shared
across the two terrain materials.
At altitude or outside coverage the original mosaics remain available.
This layer does not use the network at runtime.

### Check or fill coverage

From the project root, run `python3 tests/offline_pages.py` with Python
3.10+ and ImageMagick 7. The offline check decodes the photos, checks
import settings and compares coverage with every nonnegative sample in
the northern, southern and Gate elevation grids.

To fill missing pages, retain the original pages (including the
`16_54.jpg.import` settings template) and insets. The first command below
downloads only missing coverage from the USGS service. Use a dedicated
scratch directory outside the project and reuse it to resume.

```sh
python3 scenery/terrain/bake_pages.py /path/to/bay-scratch
python3 tests/offline_pages.py
godot --headless --import
```

The bake includes a one-sample shoreline margin and skips pages already
covered by insets or local JPEGs. USGS may update imagery between runs.

The 30 and 60 m terrain grids now finish transitioning to coarser meshes
at 10.2 and 19.6 km. Collision still reads the original elevation samples.
Run `godot --headless -s tests/sky_live.gd` to check a page over the city,
the distant Marin grid and flight clearance.

## Low passes

- The main camera keeps its terrain coverage. The Bay's grid also
  refines around the visible jet, even in replay with a remote camera.
  Both views use the same elevation samples and edge transitions.
  Flight clearance and the photo cache are unchanged.
- Across the Bay and the SFO peninsula, a 24 m repeating grain adds
  surface color and normal detail. The pattern stays fixed to the ground
  and fades with distance from the aircraft, disappearing at 384 m on
  Performance, 640 m on Balanced and 832 m on Ultra.
- Tree groups exchange a close multi-crown mesh, a middle-distance
  silhouette and a single distant crown. Presets adjust these distances
  and ground cover density. At the Marin and Presidio insets, grass,
  spreading dune vegetation and stones wrap around the camera on a
  fixed world grid. The shader uses the same elevation function as the
  ground and fades the grid before it wraps.
- The Bayshore corridor, SFO ramps and surface junctions, and the elevated
  approaches west of the Bay Bridge are original sketches traced over
  `sfo.jpg` and `downtown.jpg`. They are visual details, independent of
  collision and street traffic. Grades, gantries, bridge supports and
  intersection markings are stylized; ramps may not match the photos.
  Look for arrows on the overhead signs, roadside lamps and cars following
  the elevated decks. Each row of the in-memory route texture holds 512
  equally spaced points from one road curve. Cars use that row for both
  position and heading, including the grade through each interchange.

After import, run `godot --headless -s tests/relief.gd` for the independent
camera and aircraft grids, and `godot --headless -s tests/habitat.gd` for the tree LOD,
cover, road geometry and page budgets. For visual checks, try a low pass
north along Baker Beach, or follow the freeway west of the SFO terminals.
