# Streamed scenery textures
Branch feat/world-streaming, baseline 139c5b3. Local work units, ask-on-risk for publication, forecast ~540 authored lines.
Tests: godot --headless --path . -s tests/world_*.gd (one script per process), plus a local render with sampled Bay edge tiles.

## Specs
- S1 “I also want a photorealistic texture like we have in the bay...” — apply aerial imagery outside the built-in Bay where available. Check orientation and fallback.
- S2 “and the building need textures” — check visible roof and wall detail on streamed buildings.
- S3 “yes” to “May I download a few sample tiles from USGS, AWS Terrain and OpenFreeMap using anonymous HTTPS, without credentials, to test this in Godot?” — isolated sample only.

## Tasks
- T1 S1 delegated, implemented: terrain image materials and fixtures. Parallel independent edit surface. Risk: none. Commit 6bea649.
- T2 S2 delegated, implemented: vector attributes and architectural shading, fixtures. Parallel independent edit surface. Risk: none. Commit 6bea649.
- T3 S1–S3 inline, implemented: wire cache, streaming, materials, credits and sample validation together. Risk: item 4 (tile arrival ordering), item 3 (existing stream and settings behavior). Commit 3e06927.

## Log
L1 ok, I do see the biuldings and the terrain, but I also want a photorealistic texture like we have in the bay... and the building need textures
L2 How does the Atlas game do it?
L3 yes
L4 The existing Bay uses USGS aerial imagery, but streamed ground uses only procedural color and vector buildings are flat. Anonymous samples east of the Bay: 1 DEM, 4 vector tiles, 5 matching JPEGs; keep these outside the project. Preserve Bay-only default and offline behavior. Use coarse imagery plus nearby detail.
L5 T1 and T2: new image fixture failed before the component existed, and vector attribute tests failed before UV generation. world_aerial, world_vectors and world_terrain passed; parent repeated both changed tests. Shared material slice 6bea649 (459 authored lines including log and fixtures); medium under_budget pending. Grouped shader implementations with their fixtures; runtime wiring follows separately.
L6 T3: world_source and world_stream failed on absent photo keys/material bindings before wiring. Both now pass. world_boundaries reproduced stale imagery arriving during a rapid return without a resident parent; rejected until the disk cache can supply it. Nine local scripts (world_*, relief, lighting, tides) passed with isolated user data. Vulkan render reproduced white blocks and green ground before wiring, then showed actual neighborhood imagery, varied roofs and façade windows. Sample detail mask 13056 = 4 matching cells; distant imagery is softer and the difference in building density can still reveal the boundary. Await independent verifier and assessment.
L7 Independent probes confirmed S2, S3 and found another S1 race: a completed image could be published after the parent was evicted and requested again. world_publication reproduced a missing page error (exit 1). Shared parent residency guard now runs at both receipt and publication. world_publication, world_boundaries and world_stream passed; independent S1 recheck passed both original probes without script errors. Baseline heights and all four vector geometry hashes were preserved.
L8 T3 commit 3e06927 (221 authored lines, 680 cumulative). High-risk assessment for async handling. Review granted and approved for both implementation commits; acknowledgement consumed, authority burned. Four non-blocking follow-ups: GPU allocation backoff, independent publication assertions, distinct detail-layer test images, and a slow-photo connection limit test. No push or merge requested.
