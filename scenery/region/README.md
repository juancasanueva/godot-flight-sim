# Offline Bay

Select **Bay only** under World scenery in settings. The bundled land imagery and
regional scenery work without a network connection or a populated tile cache.
The same detail remains inside the Bay when flying beyond it in other modes.

- [Aerials](../terrain/README.md): 343 pages and six insets at about
  1.89 m/texel. The wider mosaics take over in the distance.
- [Buildings](blocks.md): textured footprint extrusions and lit windows.
  The original DataSF buildings and custom landmarks are retained.
- [Roads](roads.md): local traffic, wet pavement and pools of street lighting.
  A mipmapped light mask keeps streets visible beyond the geometry.
- Trees use the existing cypress, pine and eucalyptus meshes. These are
  inferred stands, not surveyed trees. The bake picks dark green patches
  in the photos, adds mapped street trees, excludes roads, buildings,
  SFO and existing groves, then packs up to one crown per 7.55 m square
  (5,723,137 candidates). Runtime skips water and terrain
  below 1.5 m. Trees, buildings and cars are visual detail, not collision data.

The [satellite fields](../airport/sites.gd) use the same 4 m datum as SFO.
Before scenery loads, [grading](../airport/airfield_ground.gd) levels the
shared CPU and GPU elevation data without rewriting the source rasters. The
regional builders omit trees, building footprints and road paths that enter
these reserves. Two narrow fallback grids continue the Half Moon Bay and
San Carlos approaches south of the photo mosaic. Cached or streamed terrain
replaces each grid when available; the overlapping detail tiles are excluded
so their buildings and traffic cannot appear on the runways.

The fixed grid is 40 × 56 cells of about 966 m. One worker builds CPU arrays
nearest first. The main thread uploads at most one cell per frame, drops stale
results and evicts cells outside a radius of ~2.4, 3.4 or 4.3 km depending on
quality on Normal. Extended, Far and Extreme multiply that radius by 1.5, 2
and 3 respectively. Stands thin gradually to 40% of their trees by 3.4 km;
only near trees cast shadows. Moving
the camera abruptly can briefly reveal only the underlying aerials.

## Data and rebuilding

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[Geofabrik Northern California](https://download.geofabrik.de/north-america/us/california/norcal.html),
2026-12-18 snapshot, `norcal-261218-free.gpkg.zip`. The derived regional
databases are available under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
USDA / USGS The National Map orthoimagery: see [source and tile
coverage](../terrain/README.md). The raw extract is not needed to play.

To regenerate vegetation and distant lights, first rebuild the aerial pages.
With Python 3, NumPy, Pycairo, ImageMagick 7 and a local copy of that
GeoPackage, run from the project root:

```sh
python3 scenery/region/bake_cover.py /absolute/path/to/norcal.gpkg
godot --headless --path . --import
godot --headless --path . -s tests/offline_cover.gd
godot --headless --path . -s tests/offline_region.gd
```

Keep canopy lossless without mipmaps: the bottom two bits select a quadrant
and the rest encode shade. The lighting mask uses lossless mipmaps. Both share
the same northwest origin as the terrain; neither changes the height field.
