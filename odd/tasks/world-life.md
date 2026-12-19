# Streamed world life
Trees, road lighting and traffic for online and cached tiles. Branch feat/world-life from 60ef2b5; ask-on-risk, forecast ~900 authored lines.
Runner: godot --headless --path . -s tests/<script>.gd with isolated user data and local fixtures.

## Specs
S1. “For the online data (buildings, terrain textures, roads) can we also add trees? and road lighting at night?” “Everything would work with both online streaming and previously cached tiles.” Check tile arrival orders, eviction and cache re-entry in world_stream.
S2. “Dense forests, parks and neighborhood trees.” “Placement based on satellite imagery and available vegetation data.” “Avoid buildings, roads, water and runways.” “Dynamic detail based on distance to maintain performance.” Check world_canopy and world_stream.
S3. “Warm streetlights along roads and highways.” “Illuminated intersections and distant city glow.” “Wet-road reflections when raining.” “Automatic activation at dusk.” Check world_streets and world_stream.
S4. “moving traffic with headlights and taillights” on streamed roads. Check world_streets and world_stream.

## Tasks
- T1 S1/S2 — delegated, complete bf19471, review approved: vector cover and tree buffers (parallel independent canopy surface).
- T2 S1/S3/S4 — delegated, complete 41eebc2, review approved: road lighting and moving traffic (parallel independent street surface).
- T3 S1–S4 — inline, complete b27f761, review approved: integrate tile and weather lifecycle, LOD, docs and verify. Risk items 3/4: shared Bay update and asynchronous publication.

## Log
L1. For the online data (buildings, terrain textures, roads) can we also add trees? and road lighting at night?
L2. 2026-12-19: “yes” to all three including traffic. Use the existing tile sources. No publication requested.
L3. T1 and T2 focused tests failed for missing implementations then passed. T1 forest 3,310 vs 746 park trees; T2 Forward+ fixture checked lighting, directions and grades. T1 Risk item 3: decoder compatibility. T2 street integration shares vector geometry (item 3).
L4. T3 world_stream failed four checks before integration (trees, lamps/traffic, wetness, re-entry), then passed. Seam suite: all nine tests/world_*.gd scripts and tests/offline_region.gd exited 0 with isolated headless Godot. No live HTTP or CLI change. Candidate assessment required staging the intended new paths; rerun high (asynchronous publication). Independent verification pending.
L5. Independent verification found no blockers for S1–S4. Six baseline decoder fixtures matched geometry (except intended UVs), output and exit. Forward+ world_stream passed. Combined the verifier's novel caps, lifecycle and replay probes in world_life: identical 9,113 trees in simulated HTTP and cache, valid head/tail markers, no late resurrection. No live service or performance benchmark. Rollback: revert integration first, then street generation, then optional cover decoding.
L6. bf19471: 316 authored lines, 316 cumulative. High (item 3); native review due.
L7. T1 review granted, approved and acknowledged; four non-blocking advisories.
L8. 41eebc2: 362 authored lines, 678 cumulative. High (item 3); native review due.
L9. T2 review granted, approved and acknowledged; four non-blocking advisories. T3 includes both tile arrival orders, warm and wet roads, altitude LOD and real cache eviction. Risk items 3/4.
L10. b27f761: 364 changed lines, 1,042 cumulative including generated UIDs (1,036 authored). High (items 3/4); review granted, approved and acknowledged, two non-blocking test advisories. All 11 checks passed. Local implementation complete; ask-on-risk applies only if publication is requested.
