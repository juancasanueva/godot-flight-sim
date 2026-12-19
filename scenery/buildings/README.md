# San Francisco buildings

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

## Flight model

The renderer samples local terrain under each building, batches indexed
walls and roofs by square kilometer and culls low-rise cells beyond 6.5 km.
The collision grid uses those same outlines, interpolating the section of
tapered buildings at the aircraft's height. Secondary rings are not in the source cache; broad rectangular
mid-rise lots have illustrative open courts, parapets and rooftop plants.
Elsewhere, holes are filled; terrain slopes, roof shapes, equipment, windows and colors are
approximations. Median height may miss a narrow tower on a wide podium.
Salesforce Tower, Transamerica Pyramid and Sutro Tower use original,
hand-shaped geometry. 555 California Street keeps its surveyed fluted
outline with an added crown. The game makes no network requests for buildings.

## Low-altitude detail

Fly east from Alamo Square (X 3950, Z 4857) for gabled Queen Anne rows,
then north to Pacific Heights for Italianate cornices. The two styles fit
narrow DataSF lots with approximate street-facing orientation. Downtown,
look for rooftop condenser fans, planted decks, projecting balconies,
window sashes and sun blinds. Reflections use the environment, not a
second city render. The shader filters out fine patterns at distance.

Coit Tower (6372, 1948) and the City Hall dome (5190, 4521) extend the
surveyed bases. Both have simplified contact volumes. Small fittings,
Victorian trim, gables and parked cars are decorative. All seven original
kit meshes are bundled; Blender is not required to fly.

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
code executor in offline Blender 5.3. The second district check also
reads back the Alamo Square instance positions on the GPU renderer.

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P scenery/buildings/districts/build.py
godot --headless --import
godot --headless -s tests/districts.gd
godot --audio-driver Dummy --disable-vsync -s tests/districts.gd
```
