# New York landmark kit

The tracked `landmarks.glb` is ready for Godot 4.8. No runtime model
download, Blender installation or MCP connection is needed to play.

This original, stylized flight-scale artwork includes the Statue of Liberty
and Fort Wood, One World Trade Center, the Empire State and Chrysler
buildings, six bridges, the Narrows interchange, lighting and a sedan.
Cable diameters and lights are exaggerated for visibility. Bridge lengths
use the same fixed Mercator scale as `scenery/nyc/geo.gd`; deck grades
approximate the local terrain. The interchange represents selected ramps,
not a complete road network. Contact checks approximate solid landmarks,
decks, main towers and ramps, not individual cables or every support.

Road alignments and ramp control points: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
(ODbL), via [OpenFreeMap](https://openfreemap.org/). The artist-authored
models do not embed any third-party meshes.

## Rebuild

1. Start a **separate disposable** factory-startup Blender 5.3 session from
   the repository root, with the Blender MCP add-on on a private loopback
   port. Connect the local MCP server to that port. No asset services are
   needed. Do not use a session containing work.
2. Submit the full text of `models/nyc/landmarks.py` as the `code` argument
   of Blender MCP's `execute_blender_code`. This replaces the GLB and
   prints the exported object and vertex counts. Close the disposable
   scene without saving. The GLB contains overlapping local objects; their
   names and glTF extras are required for placement, collisions and traffic.
3. Let Godot reimport the GLB, preserving node metadata. Run
   `godot --headless --path . -s tests/nyc_landmarks.gd` from the root.
   Run the same script without `--headless` to check changing vehicle
   transforms, which the headless renderer does not retain.
