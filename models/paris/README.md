# Paris landmark kit

Godot imports `landmarks.glb` directly. Blender and MCP are only needed to
rebuild this original flight-scale artwork. The kit includes seven monuments,
ten Seine crossings (both arms of Pont Neuf count separately), three A1
flyovers at Porte de la Chapelle, a car and switchable lights.

The survey and renderer share the anchors in
`scenery/paris/landmarks/reserves.gd`. Road alignments and ramp control
points: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
(ODbL), via [OpenFreeMap](https://openfreemap.org/). There are no imported
third-party meshes. Lattice members, lights and sculpture are stylized.
Bridge crowns are 10 m above the simulation's river datum, with wider
navigation openings for the two boat lanes. Ramps follow selected links,
not the entire interchange. Contact volumes approximate the major solids,
vaults and decks, not individual braces, lamp posts or carvings.

The Luxor obelisk at Place de la Concorde has a 23 m tapered monolith
with a gilded tip on a 6 m stepped pedestal. Its exported height and
half-width pairs also define the collision profile.

## Rebuild

1. From the repository root, start a separate disposable factory-startup
   Blender 5.3 instance with the Blender MCP add-on on a private loopback
   port. Connect the local Blender MCP server to that port. No asset
   services are required. Never use a scene containing work.
2. Assemble one payload from the existing NYC mesh primitive definitions,
   the survey's Python-compatible span array, and the Paris generator:

   ```sh
   sed '/^stone = paint/,$d' models/nyc/landmarks.py
   sed -n '/^const BRIDGES := /,$ { s/^const BRIDGES := /bridges = /; p; }' scenery/paris/landmarks/reserves.gd
   cat models/paris/landmarks.py
   ```

   Send the concatenated output as the `code` argument to Blender MCP's
   `execute_blender_code`. This replaces the GLB and reports object and
   vertex counts. Close the disposable Blender instance without saving.
3. Reimport the GLB preserving names and extras. The overlapping meshes
   use local coordinates; Godot positions them and reads the exported pier
   stations, tower section and flyover routes for traffic and collision.
   Run `godot --headless --path . -s tests/paris_landmarks.gd` from the root.
   Repeat without `--headless` to check vehicle motion and replay.
