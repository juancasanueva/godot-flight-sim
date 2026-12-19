# World streaming · feat/world-streaming
Extend flight past the Bay. Base 9c3c8b2. Godot 4.8 headless fixtures, integration and regression scripts.
Delivery: ask-on-risk, ~1500 authored lines estimated, local work units only.
## Specs
S1 "lets do it" — accepted "world streaming engine with local disk caching": load real elevation, buildings and roads on demand; verify bounded residency, failures and reuse from disk.
S2 "preserving our handcrafted San Francisco scenery while dynamically generating everything beyond it" — protect Bay and SFO; verify crossing the perimeter and sampling the rendered terrain outside.
## Tasks
T1 S1–S2 delegated, done 9aff632: projected DEM terrain, seam and sample fixtures. Independent geometry in parallel with T2/T3. Risk: none.
T2 S1 delegated, done ad4c784: vector decoder, building/road mesh and fixtures. Independent vector geometry parallel with T1/T3. Risk: none.
T3 S1 delegated, active: bounded online fetch and disk cache, offline tests. Independent transport parallel with T1/T2. Risk: item 4 asynchronous completions.
T4 S1–S2 inline, pending: lifecycle, flight and settings, integration tests and documentation. Risk: items 3 and 4 shared height/flight behavior and worker lifecycle.
T5 S1–S2 delegated, pending: independent verification and regression checks.
## Log
L1 lets do it
L2 2026-12-19. Accepted recommendation above. Assumptions: opt-in online mode, cache-only reuse and original offline default. Keep the existing flat projection; not a globe. Protect all 35 local z12 tiles. Use local fixtures for verification; no live tile downloads without explicit permission.
L3 T1 RED missing script → GREEN world_terrain, confirmed independently. 249 authored changes; medium under_budget.
L4 T2 RED missing script → GREEN world_vectors, parent rerun passed. 677 cumulative authored changes; medium under_budget. T3 offline fake transport and disk cache tests passed after RED for duplicate delivery; parent rerun passed.
