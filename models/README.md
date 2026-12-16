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
The 4096² color, roughness and tangent-space normal maps are embedded in
`jet.glb`; no external images or fonts are needed. The fin has a separate
UV island on each side so the fleet number reads left to right from either
side. The four moving pieces keep their original UVs at export so the paint
stays aligned as the control surfaces move.

The default Pacific Haze finish and three alternate schemes (Sunset Relay,
Blue Comet and Sea Glass) share one set of maps. `effects.set_livery(index)`
changes the finish without loading a new model. The aircraft's arcade
attitude poses the separate meshes; they do not affect gameplay. See the
[cockpit guide](../flight/cockpit/README.md) for interior artwork.

Run `godot --headless -s tests/finish.gd` after import to check the maps,
paint selection, moving surfaces, cockpit materials and canopy tracking.

Units are metres, Godot +Y up, -Z forward. The jet's aft glow is centered at
`(0, -0.04, 6.99)`. The bridge origin is at sea level halfway between the two
towers, with local -Z toward Marin and +Z toward San Francisco.
