# World streaming · feat/world-streaming
Extend flight past the Bay. Base 9c3c8b2. Godot 4.8 headless fixtures, integration and regression scripts.
Delivery: ask-on-risk, ~1500 authored lines estimated, local work units only.
## Specs
S1 "lets do it" — accepted "world streaming engine with local disk caching": load real elevation, buildings and roads on demand; verify bounded residency, failures and reuse from disk.
S2 "preserving our handcrafted San Francisco scenery while dynamically generating everything beyond it" — protect Bay and SFO; verify crossing the perimeter and sampling the rendered terrain outside.
## Tasks
T1 S1–S2 delegated, done 9aff632: projected DEM terrain, seam and sample fixtures. Independent geometry in parallel with T2/T3. Risk: none.
T2 S1 delegated ad4c784, done with inline density fix ddc2164: vector decoder, building/road mesh and fixtures. Independent vector geometry parallel with T1/T3. Risk: none.
T3 S1 delegated, done 695b369: bounded online fetch and disk cache, offline tests. Independent transport parallel with T1/T2. Risk: item 4 asynchronous completions.
T4 S1–S2 inline, done 236a415: lifecycle, flight and settings, integration tests and documentation. Risk: items 3 and 4 shared height/flight behavior and worker lifecycle.
T5 S1–S2 delegated, done with T4 probes in 236a415: independent verification and regression checks.
## Log
L1 lets do it
L2 2026-12-19. Accepted recommendation above. Assumptions: opt-in online mode, cache-only reuse and original offline default. Keep the existing flat projection; not a globe. Protect all 35 local z12 tiles. Use local fixtures for verification; no live tile downloads without explicit permission.
L3 T1 RED missing script → GREEN world_terrain, confirmed independently. 249 authored changes; medium under_budget.
L4 T2 RED missing script → GREEN world_vectors, parent rerun passed. 677 cumulative authored changes; medium under_budget. T3 offline fake transport and disk cache tests passed after RED for duplicate delivery; parent rerun passed.
L5 User: 1. T3 1032 cumulative authored changes. Review review-542894a8edd0dc0f approved and acknowledged, eight informational warnings. Begin T4.
L6 T4 initial RED missing bay.stream, subsequent GREEN world_stream headless and rendered Vulkan: preview cancellation, restore, disk-only crossing, road mesh, 1200 m mountain contact, wait on missing tiles, eviction and flight ceiling. T5 independent probes plus regression suite. Live fetch unverified pending authorization.
L7 All 144 documented headless scripts passed (flyby and performance excluded). Independent probes exposed a 13 m diagonal corner crack and 9.21 m southern seam step. Reproduced both RED, added tests/world_boundaries.gd and tests/bay_edge.gd. Applied diagonal corner ownership and split only the regional edge triangles to retain all 256 samples. Both tests GREEN independently (south seam now 0.02 m). Rechecked world_terrain and world_stream headless plus Vulkan after correction.
L8 T4 integration pending live service validation before freeze. No transfer yet. Request limited public GETs from s3.amazonaws.com/elevation-tiles-prod and tiles.openfreemap.org, using no credentials.
L9 User: 1. Authorized anonymous public sample downloads. Godot HTTP 200: 12/658/1583 (127926 bytes), OpenFreeMap TileJSON and 14/2632/6335 (233912 bytes). Fresh cache-only flight loaded terrain and 160000 building vertices but zero road vertices. T2 reopened for a bounded per-layer budget.
L10 T2 dense fixtures RED in both orders → GREEN tests/world_vectors.gd after splitting the existing 160k-vertex budget. ddc2164, 1074 cumulative authored changes; medium under_budget. Risk: none (private per-tile mesh budget).
L11 T4 anonymous Godot live flight check limited to Hayward 12/658/1584 and 14/2635/6338 plus TileJSON: HTTP 200, terrain loaded, both buildings and roads rendered to mesh, flight resumed. San Leandro cache-only in separate headless and Vulkan processes: 127995 building vertices and 18820 road vertices. Confirmed visual result; streamed land uses procedural colors, not aerial imagery.
L12 T5 targeted world_stream, world_boundaries, bay_edge, world_source and world_terrain checks passed again after the dense vector change. T4 keeps settings, stream consumer, flight behavior, tests and docs together for rollback.
L13 User: 1. Final review review-aeb35f49c3ea856e granted, approved and acknowledged for 695b369..236a415. Five informational warnings; no blocking findings. T4 and T5 closed. 1,825 cumulative authored changes through 236a415. No publication requested.
