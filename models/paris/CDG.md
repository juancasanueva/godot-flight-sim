# Charles de Gaulle terminal kit

Godot uses `cdg.glb` and `cdg_bounds.json` together. Rebuild both after
moving a building. Blender and Blender MCP are not needed to fly.

## Rebuild

From the repository root, run the following in Bash with Blender 5.3 and
the Blender MCP add-on installed. This starts a disposable factory scene
and calls the add-on in-process without starting a server or using the
network. It overwrites both generated files.

```bash
blender -b --factory-startup --python-exit-code 1 --python-expr '
from pathlib import Path
import runpy
addon = Path.home() / ".config/blender/5.3/scripts/addons/blender_mcp.py"
server = runpy.run_path(str(addon))["BlenderMCPServer"]()
source = Path("models/nyc/landmarks.py").read_text().split("stone = paint")[0]
print(server.execute_code(source + Path("models/paris/cdg.py").read_text())["result"])
'
```

Check for 29 objects and 576 bounds. Reimport the GLB in Godot and check
the T1 ring, the two 2F fingers, long K/L/M halls, T3 and four towers.

## Coordinates and detail

The origin is `Geo.project(2.56762, 49.0041)` at apron level. The generator
rotates the airport grid into east/south axes before export. Each bounds
row holds `[east, south, width, depth, height, angle]` in metres and radians.
The first two values mark the footprint centre; the width axis points
along `(cos(angle), sin(angle))`. The boxes approximate the main volumes,
not antennae, overhangs or every ramp.

Positions and dimensions are adapted from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
(ODbL). All meshes are original stylized models for low-altitude flight.
The generator sweeps ribbed roofs along curved paths and builds the
terminal drum around an open atrium. Airfield surfaces, vehicles and
boarding bridges are separate from the kit.

## Aprons, stands and traffic

The ground plan and stand data are derived from © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright), 21 December 2026.
The derived database is available here under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)
in [cdg.json](../../scenery/paris/airports/cdg.json). Coordinates are in the
same east/south frame as the kit. The simulator retains the four OurAirports
runways. Taxi widths, service roads, stop positions and two extra return
lanes for simulated traffic are approximations, not navigation data.

To rebuild, supply local OSM 0.6 map XML extracts (including all referenced
nodes) with these bounding boxes, west/south/east/north in degrees:

| File | Bounding box |
| --- | --- |
| north.xml | 2.507,49.018,2.583,49.031 |
| west.xml | 2.51,49.009,2.555,49.019 |
| east.xml | 2.555,49.009,2.612,49.019 |
| south.xml | 2.54,48.990,2.615,49.000 |
| cargo.xml | 2.51,48.996,2.54,49.009 |
| gates.xml | 2.600,48.999,2.613,49.009 |
| t2.xml | 2.54,48.999,2.60,49.010 |

From the repository root, with Python 3 and librsvg's rsvg-convert on PATH:

```sh
python3 scenery/paris/airports/bake_cdg.py /path/to/extracts
godot --headless --path . --import
godot --headless --path . -s scenery/paris/airports/bake_road_mask.gd
godot --headless --path . -s tests/cdg_clearance.gd
godot --headless --path . -s tests/paris_airports.gd
```

The bake writes a pavement texture and a plan containing guidance paths,
lights, stand references and parked jet poses. It filters competing bays
and measures boarding bridges against the Blender bounds. If the survey
changes, check the grading zones and stand letters before shipping.


Rebuild the road mask whenever pavement, terminal bounds or runways change.
The mask reserves the actual airport footprint plus a 9 m road clearance.
The wider terrain grading zones do not cut through nearby access roads.
