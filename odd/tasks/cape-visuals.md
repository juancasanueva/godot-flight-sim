# Cape Town visuals and UCT — feat/cape-visuals
Raise Cape Town's visual quality and add the University of Cape Town. Base 796bef0. Delivery: ask-on-risk, local work units, no publishing.
Runner: `godot --headless --path . -s tests/<name>.gd`; renders through a scratch Wayland capture script; Blender MCP (safe mode).
## Specs
S1. “lets improve the Cape Town map... in visuals, models, textures, all you can think of.” Assumed scope, from a ten-view survey: southern-hemisphere sun and clearer air; sandstone cliffs and ground detail; Cape building finishes; houses on the empty Cape Flats; harbour landmarks; the tablecloth cloud. Other cities must not change. Check renders before/after and frame time.
S2. “Also, make a 3d model of University of Cape Town using blender” Build Upper Campus through Blender MCP from its mapped footprints, sited on the slope, with contact.
S3. “start the game while you work” Run from a snapshot so edits cannot disturb the session.
## Tasks
- T1 S1 inline: sun position and clear air for Cape Town.
- T2 S1 inline: terrain shader with sandstone, fynbos and urban ground.
- T3 S1 inline: building palette, Bo-Kaap and residential infill bake.
- T4 S2 inline: UCT model, siting, contact.
- T5 S1 inline: harbour landmarks and container terminal.
- T6 S1 inline: tablecloth cloud.
- T7 S1–S3: frame time, regressions, docs.
## Log
L1. 2026-12-21 lets improve the Cape Town map... in visuals, models, textures, all you can think of. Also, make a 3d model of University of Cape Town using blender
L2. 2026-12-21 “start the game while you work” — launched from ~/.cache/bay-flight-play.
L3. Survey findings: sky uses San Francisco's latitude in every city, so the sun crosses the south and Table Mountain's north face is in shade. OSM has few footprints on the Cape Flats. 31.7 m relief and 10 m imagery blur the cliffs. New York glass palette on every building. Sites without a high-risk item: inline, no writer reason (shared shaders and bake overlap).
