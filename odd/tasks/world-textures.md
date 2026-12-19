# Streamed scenery textures
Branch feat/world-streaming, baseline 139c5b3. Local work units, ask-on-risk for publication, forecast ~540 authored lines.
Tests: godot --headless --path . -s tests/world_*.gd (one script per process), plus a local render with sampled Bay edge tiles.

## Specs
- S1 “I also want a photorealistic texture like we have in the bay...” — apply aerial imagery outside the built-in Bay where available. Check orientation and fallback.
- S2 “and the building need textures” — check visible roof and wall detail on streamed buildings.
- S3 “yes” to “May I download a few sample tiles from USGS, AWS Terrain and OpenFreeMap using anonymous HTTPS, without credentials, to test this in Godot?” — isolated sample only.

## Tasks
- T1 S1 delegated, in progress: terrain image materials and fixtures. Parallel independent edit surface. Risk: none. Commit pending.
- T2 S2 delegated, in progress: vector attributes and architectural shading, fixtures. Parallel independent edit surface. Risk: none. Commit pending.
- T3 S1–S3 inline, pending: wire cache, streaming, materials, credits and sample validation together. Risk: item 4 (tile arrival ordering), item 3 (existing stream and settings behavior). Commit pending.

## Log
L1 ok, I do see the biuldings and the terrain, but I also want a photorealistic texture like we have in the bay... and the building need textures
L2 How does the Atlas game do it?
L3 yes
L4 The existing Bay uses USGS aerial imagery, but streamed ground uses only procedural color and vector buildings are flat. Anonymous samples east of the Bay: 1 DEM, 4 vector tiles, 5 matching JPEGs; keep these outside the project. Preserve Bay-only default and offline behavior. Use coarse imagery plus nearby detail.
