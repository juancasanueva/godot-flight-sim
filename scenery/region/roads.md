# Offline Bay roads and traffic

The bundled `roads.res` adds 8,417 km of roads across 1,124 occupied cells,
including Oakland, the Peninsula and the towns around SFO. The data comes
from Geofabrik’s Northern California GeoPackage, © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright)
([ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)).

Local streets through motorways are included. In San Francisco, the bake
skips OSM spans that run along an existing district street (within 10 m
of its axis and 30° of either direction). Cross streets keep their source
geometry through intersections; dead ends are not extended. Hand-built
freeway decks and SFO stay masked in all directions. The bake omits
service drives, bridges and tunnels.

Pavement follows the local terrain, not surveyed engineering grades.
The district and regional shaders follow the same terrain triangles as the
camera and aircraft change the grid spacing. At a crest, the shader adjusts
depth where a road triangle would cut into the slope. The peninsula uses its
fixed grid. Traffic follows the surface on individual loops, not through an
intersection routing simulation.

To check the rendered pavement, run `godot --path . -s tests/bay_road_clearance.gd`
with a display. The test compares road coverage with and without terrain.
Headless runs check the mesh offsets and terrain bindings only.

Estimated lanes follow road width and direction. Cars use staggered spacing
averaging 29 m per lane on main roads and 49 m on side streets.

Road surfaces use terrain-following bends and rounded ends. Lane paint
fades at intersections. The district junction bake uses the original
unsplit street axes and the packed regional approaches. It opens 735
crossings on 628 city blocks without rerouting the signal traffic.
Rebuild junctions after changing either road source.

## Rebuild from a local extract

Run from the imported project root with Godot 4.8 and Python 3. No network
access or extra Python packages are needed.

```sh
python3 tests/offline_routes.py
python3 tests/offline_bake_command.py
work=$(mktemp -d)
godot --headless --path . -s scenery/region/bake_roads.gd -- mask "$work/mask.csv"
python3 scenery/region/bake_roads.py /absolute/path/to/norcal.gpkg "$work/mask.csv" "$work/routes.bin"
godot --headless --path . -s scenery/region/bake_roads.gd -- pack "$work/routes.bin"
godot --headless --path . -s scenery/region/bake_junctions.gd
godot --headless --path . -s tests/offline_roads.gd
godot --headless --path . -s tests/offline_junctions.gd
```

The Godot road bake accepts only `mask <mask.csv>` or `pack <routes.bin>`.
Invalid commands exit with code 2 before opening files.
If opening a file or writing the mask fails, the command prints the path
and exits with code 1. Discard any partial mask before retrying.

Each zero-based zoom-15 cell owns the strips whose midpoints fall in it.
Each record starts with (sample count, half-width in metres), followed by
that many (east, south) coordinates. A negative width denotes one-way travel
in sample order. Traffic uses 17 evenly spaced samples per strip, matching
each row of the runtime route texture. The shared motorway shader advances
the cars and lights their lamps. Eviction frees the mesh and route texture.
