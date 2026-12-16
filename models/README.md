# Bay Flight models

Both GLBs are original, visual-only artwork. The jet is an unarmed interpretation
with a fictional Pacific Haze livery. The Golden Gate Bridge uses exaggerated
cable thickness and custom approaches for visibility at flight distances.
Neither asset is a survey or an engineering model.

The files were generated with Blender MCP's `execute_blender_code` tool in
an isolated Blender 5.3 process, using local stdio instead of a network listener.
The GLBs are ready for Godot; Blender is only needed to edit and rebuild them.
From the repository root, regenerate both directly with:

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/build.py
```

Append `-- jet` to rebuild only the aircraft. Its panel lines, fasteners, wear
and markings are drawn in `models/jet_art/skin.py` with Blender's bundled NumPy.
The 2048² color and 512² roughness maps are embedded in `jet.glb`; no external
images or fonts are needed. The fin has a separate UV island on each side so
the fleet number reads left to right from either side.

Units are metres, Godot +Y up, -Z forward. The jet's aft glow is centered at
`(0, -0.04, 6.99)`. The bridge origin is at sea level halfway between the two
towers, with local -Z toward Marin and +Z toward San Francisco.
