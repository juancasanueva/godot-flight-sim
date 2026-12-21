# Rebuilding the SFO terminal

The simulator uses [terminal.glb](terminal.glb) offline. To rebuild **only**
this model, run the following from the repository root with Blender 5.3
and the Blender MCP add-on installed. The command uses a disposable
background scene, without starting a socket or touching the live scene.

```bash
blender -b --factory-startup --python-exit-code 1 --python-expr '
from pathlib import Path
import runpy
addon = Path.home() / ".config/blender/5.3/scripts/addons/blender_mcp.py"
server = runpy.run_path(str(addon))["BlenderMCPServer"]()
source = Path("scenery/airport/build.py").read_text().split("# Shared apron kit")[0]
print(server.execute_code(source)["result"])
'
godot --headless --path . -s tests/sfo_roofs.gd
```

The test reads the exported bytes directly. Expect seven named meshes,
including an 83.9 m tower, and no road obstructions. Reimport the GLB in
Godot before flying. Check the SFO sign from the west, the six vaulted
roof bays from above, and the blue tower spine and red beacons at night.

## Keeping the terminal aligned

[build.py](build.py) places the six piers and eight hangars using the
800-unit grid of [sfo.jpg](sfo.jpg). Keep the active gate indices and
lounge walls aligned with [apron operations](apron/operations.gd).
The rest of the script after the split also writes shared assets.

[sfo_terminal.py](sfo_terminal.py) builds the landside architecture around
`apron(284, 500)` = (8092.9888, 22621.58) in world X/Z. Heights are metres
above apron level (world Y = 4). The architecture is stylized, not surveyed.

- Keep radii 170–201 m clear for the road loop. The garage ends at 150 m.
- The west approach passes under the International Terminal, through a
  44 m opening with 10.9 m headroom. The AirTrain crosses above the road.
- Keep the roof and skylight surfaces at separate heights. Adjacent curved
  roof panels share edges, not overlapping faces.
