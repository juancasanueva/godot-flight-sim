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
