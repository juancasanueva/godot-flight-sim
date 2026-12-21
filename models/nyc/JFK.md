# John F. Kennedy terminal kit

Keep `jfk.glb` and `jfk_bounds.json` together. The simulator loads the mesh
offline; its matching footprints drive building contact, road clearance
and jet bridge placement. Blender is only needed to rebuild the kit.

## Rebuild the architecture

Run from the repository root with Blender 5.3 and the Blender MCP add-on
installed. The following command overwrites both generated files. It
runs the add-on in a disposable scene without a socket or network access.

```bash
blender -b --factory-startup --python-exit-code 1 --python-expr '
from pathlib import Path
import runpy
addon = Path.home() / ".config/blender/5.3/scripts/addons/blender_mcp.py"
server = runpy.run_path(str(addon))["BlenderMCPServer"]()
source = Path("models/nyc/landmarks.py").read_text().split("stone = paint")[0]
print(server.execute_code(source + Path("models/nyc/jfk.py").read_text())["result"])
'
```

Expect 15 objects and 63 bounds. If a footprint moves, rebake the stands
and road mask before checking the scenery in Godot. Inspect the bend in
T4 concourse B, T5's east pier, the TWA shell roof and the control tower
south of T4.

## Coordinates and scope

The origin is `Geo.project(-73.7835, 40.641)` at apron level. Each row is
`[east, south, width, depth, height, angle]` in metres and radians, with
the width axis pointing along `(cos(angle), sin(angle))`. The rotated boxes
cover the main structures, not every eave, rooftop unit or antenna.

The footprints in [jfk.py](jfk.py) are adapted from © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright), 21 December 2026,
under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
T4 follows the outer way of relation 22764807; the control tower uses
node 5561856349. The original, stylized meshes include both Terminal 1
structures and the former Terminal 7 building as mapped. A building's
presence does not imply active passenger service.
