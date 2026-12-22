# San Francisco landmarks and streets

The city's buildings come from the [Bay survey](../sf/README.md). This folder
holds the hand-made landmarks, the street strips with their parked cars, and
`sf.res`, an older footprint set that only the offline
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

## Landmarks

Salesforce Tower, the Transamerica Pyramid and Sutro Tower are original,
hand-shaped geometry. The collision grid uses their outlines, interpolating
the section of tapered buildings at the aircraft's height.
Coit Tower (6372, 1948) and the City Hall dome (5190, 4521) have simplified
contact volumes. Blender is not required to fly.

## Streets

Street strips follow the [traffic centerlines](../waterfront/README.md)
and an approximate grid around Alamo Square. The strips share the terrain
height sampler. Lane widths, sidewalk joints, crosswalks and parking are
illustrative. Not every road is covered, and the surface can clip into
steep terrain or vegetation. Detail batches retire by 2.4 km. A lighter
strip continues the asphalt to 5.4 km to meet [regional roads](../region/roads.md).
District curbs and parking open at mapped cross streets.

## Ballpark and rotunda

Fly over **Oracle Park** (7810, 4610) from the bay to see the open
diamond, stepped grandstand, canopy, lights and scoreboard. The **Palace
of Fine Arts** (2629, 1889) replaces the sealed rotunda and flank shells
with an open dome, paired columns and curved colonnades. These are original
interpretations of the local aerials, not measured architectural models.
The same section outlines drive collision even when distant details retire.

Curbside furniture streams in one kilometre cell per frame, nearest first.
Signals, lamps and benches shrink into the pavement at the preset limit.
Rain darkens the asphalt; projected highlights approximate reflections of
the paired lamps, without tracing rays through other buildings. Check these
districts after import with `godot --headless -s tests/neighborhoods.gd`.

## Rebuild district kit

To regenerate the meshes locally, run the Blender command below from
the project root. The bundled copy was built with Blender MCP's local
code executor in offline Blender 5.3.

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P scenery/buildings/districts/build.py
godot --headless --import
godot --headless -s tests/districts.gd
```
