# San Francisco streets

The city's buildings and landmarks come from the [Bay survey](../sf/README.md).
This folder holds the street strips with their parked cars, and `sf.res`, an older footprint set that only the offline
[side street tool](../waterfront/side_streets.gd) still reads.

`sf.res` is an offline conversion of [Building Footprints, City and County
of San Francisco](https://data.sf.gov/d/ynuv-fyni) (DataSF, dataset
`ynuv-fyni`, [Open Data Commons Public Domain Dedication and License](https://opendatacommons.org/licenses/pddl/1-0/)).
The source includes 177,023 footprints derived from the 2010 Pictometry
model and refined against parcel lines, with LiDAR-derived heights. This
is a historical snapshot, not an inventory of today's buildings.

## Rebuild

Download the [DataSF CSV](https://data.sf.gov/api/v3/views/ynuv-fyni/export.csv?accessType=DOWNLOAD)
outside the project. The snapshot accessed 2026-12-16 had SHA-256
`936510a74f1c91aa2a87f2a904f7483a83508226e7196c7af5dcfbcb11baa2db`.
From the project root, run:

```sh
godot --headless --path . -s scenery/buildings/bake.gd -- /absolute/path/to/footprints.csv
godot --headless --path . -s tests/buildings.gd
```

The converter projects the first outer ring into the terrain's Web
Mercator frame, snaps positions to 25 cm and simplifies walls within
1.5 m (0.4 m above 25 m). It drops very small, low or invalid shells and
reserves five source IDs for custom landmarks. The compressed resource
holds 162,036 footprints. Each record starts with (vertex count, median
height in meters from `hgt_median_m`), then its (east, south) vertices.

## Streets

Street strips follow the [traffic centerlines](../waterfront/README.md)
and an approximate grid around Alamo Square. The strips share the terrain
height sampler. Lane widths, sidewalk joints, crosswalks and parking are
illustrative. Not every road is covered, and the surface can clip into
steep terrain or vegetation. Detail batches retire by 2.4 km. A lighter
strip continues the asphalt to 5.4 km to meet [regional roads](../region/roads.md).
District curbs and parking open at mapped cross streets.

## Furniture

Curbside furniture streams in one kilometre cell per frame, nearest first.
Signals, lamps and benches shrink into the pavement at the preset limit.
Rain darkens the asphalt; projected highlights approximate reflections of
the paired lamps, without tracing rays through other buildings. Check these
districts after import with `godot --headless -s tests/neighborhoods.gd`.
