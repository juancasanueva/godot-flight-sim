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
tapered buildings at the aircraft's height. Courtyards and secondary rings
are filled; terrain slopes, roof shapes, equipment, windows and colors are
approximations. Median height may miss a narrow tower on a wide podium.
Salesforce Tower, Transamerica Pyramid and Sutro Tower use original,
hand-shaped geometry. 555 California Street keeps its surveyed fluted
outline with an added crown. The game makes no network requests for buildings.
