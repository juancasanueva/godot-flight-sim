# Rio de Janeiro — feat/rio
Fourth offline-first city. Local work-unit commits, ask-on-risk publication, estimate 1,800 authored lines plus generated data. Baseline 8b888ba0bf2df8003ee661c61c07294a1691a662.
Godot 4.8 headless focused scripts, existing-city regressions and display checks. No publishing.
## Specs
S1. “ok, now lest implement a new city: Rio de Janeiro.” Select, fly, change city and return without regressions.
S2. “It has to have the same level of detail as San Francisco, Paris, NY and the Atlas game: roads, highways, ramps, bridges, buildings, traffic, trees, ships, all effects, weather, sea waves, etc...” Check physical relief, mapped streets and buildings, moving traffic, vegetation, lighting, ocean and ships. Assess visual limits.
S3. “The status of corcobado, airports with air traffic, etc. You can reuse some models like the ships, passenger planes, helicopters, etc.” Verify Christ the Redeemer, Sugarloaf, Rio–Niterói Bridge, Galeão, Santos Dumont and Jacarepaguá, with traffic.
S4. “Like San Francisco, NY, Paris, it has to have a built in area and then the rest you get online as you move...” Test offline scenery and transition to streamed districts.
S5. “Also, remember to use blender mcp to create any 3d model you need. (like bridges, statue of christ of corcobado, highway ramps, etc)” Use local Blender MCP to export bespoke models. Reuse existing models and mapped geometry otherwise.
## Tasks
- T1 S1,S4 inline: projection and bounds; done 529f53f.
- T2 S2,S4 delegated: offline terrain, imagery, district pack and stream edges; in progress, parallel data unit.
- T3 S2,S3,S5 delegated: Blender MCP landmarks, bridge and ramps; in progress, parallel model unit.
- T4 S2,S3 delegated: airfields and air traffic; done 78026aa, parallel airport unit.
- T5 S1–S5 inline: harbor, globe, map, flight and effects integration; in progress.
- T6 S1–S5 delegated: independent verification of shared destination and streaming contracts (risk 3); pending.
## Log
L1. ok, now lest implement a new city: Rio de Janeiro. It has to have the same level of detail as San Francisco, Paris, NY and the Atlas game: roads, highways, ramps, bridges, buildings, traffic, trees, ships, all effects, weather, sea waves, etc... The status of corcobado, airports with air traffic, etc. You can reuse some models like the ships, passenger planes, helicopters, etc. Like San Francisco, NY, Paris, it has to have a built in area and then the rest you get online as you move... Also, remember to use blender mcp to create any 3d model you need. (like bridges, statue of christ of corcobado, highway ramps, etc)
L2. 2026-12-21 “yes” to anonymous public HTTPS downloads from OpenFreeMap, AWS, Sentinel-2, OurAirports and Rio municipal data portal. No credentials. Assumption: Rect2i(1553,2313,6,6), center (1556,2316), 9012 m tile width, 54 km square.
L3. T1 absent projection failed, then rio_geo, paris_geo, nyc_geo passed. 65 authored lines. Native medium under_budget. T2–4 run in parallel on separate data, Blender and airport surfaces; settle footprints before final bake.
L4. T5 starts with independent city selector and Rio entry while data and assets are built. Flight and route checks wait for the pack.
L5. T4 airport integration and Rio, NYC and Paris airfield tests passed; spot-checked rio_airports. 254 changed lines including log. Committed assessment medium under_budget with other units excluded. Keep Blender pack, source and runtime together despite size so model metadata and paths agree.
