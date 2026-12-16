# Bay Flight models

Both GLBs are original, visual-only artwork. The jet is an unarmed interpretation
with a fictional Pacific Sun livery. The Golden Gate Bridge uses exaggerated
cable thickness and custom approaches for visibility at flight distances.
Neither asset is a survey or an engineering model.

The files were generated with Blender MCP's `execute_blender_code` tool in
an isolated Blender 5.3 process, using local stdio instead of a network listener.
The GLBs are ready for Godot; Blender is only needed to edit and rebuild them.
From the repository root, regenerate both directly with:

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/build.py
```

Units are metres, Godot +Y up, -Z forward. The jet's aft glow is centered at
`(0, -0.04, 6.99)`. The bridge origin is at sea level halfway between the two
towers, with local -Z toward Marin and +Z toward San Francisco.
