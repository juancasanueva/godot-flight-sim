# Rio de Janeiro–Galeão terminal kit

Keep [galeao.glb](galeao.glb) and [galeao_bounds.json](galeao_bounds.json)
together. The simulator loads both offline. If you move a building,
[rebake the ground plan and road mask](../../scenery/rio/airports/GALEAO.md)
so parked aircraft, boarding bridges and roads follow the new walls.

## Rebuild

Run from the repository root with Blender 5.3 and the Blender MCP add-on
installed. This overwrites both assets in a disposable scene, without
opening a server socket.

```bash
blender -b --factory-startup --python-exit-code 1 --python-expr '
from pathlib import Path
import runpy
addon = Path.home() / ".config/blender/5.3/scripts/addons/blender_mcp.py"
server = runpy.run_path(str(addon))["BlenderMCPServer"]()
source = Path("models/nyc/landmarks.py").read_text().split("stone = paint")[0]
print(server.execute_code(source + Path("models/rio/galeao.py").read_text())["result"])
'
```

Expect **8 objects and 93 bounds**. Import the kit in Godot and check
the two curved roofs, the junction of Píer Sul and T2, and the U-shaped
parking deck inside T2. At night, check both rows of lounge windows and
the tower beacons.

## Geometry

The plan origin is `Geo.project(-43.2496, -22.8166)` at apron level.
Each box is `[east, south, width, depth, height, angle]` in metres and
radians. The width axis points along `(cos(angle), sin(angle))`.
Contact boxes cover the main structures, not antennas, roof ribs or eaves.

[The generator](galeao.py) uses the administration building's 35.6°
axis to lay out the halls. T1 and T2 each have a continuous swept façade,
with eighteen overlapping contact boxes following its outer arc. Do not
replace the roof with separate overlapping slabs: they can flicker at
the joins. The stepped roof profiles, materials and night lighting are
stylized, not architectural surveys.

## Source

The plan and derived footprints use data © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright), 21 December 2026,
under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Key ways: 224637843 and 224637844 (T1 and T2), 224637845 (connector),
369508223 (Píer Sul), 148284676 (parking) and 148284647 (control tower).
