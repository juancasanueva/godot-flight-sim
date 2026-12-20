# Paris destination — feat/paris
Third offline-first city. Local work-unit commits, ask-on-risk publication, estimate 1,900 authored lines plus generated data. Baseline fbcd6b38c338a90a93958a9f4bffbecf3d9738c0.
Godot 4.8 headless focused scripts, existing-city regressions and isolated rendering checks. No publishing.
## Specs
S1. “ok, now lest implement a new city: Paris.” Select, fly, change city and return without altering other cities.
S2. “It has to have the same level of detail as San Francisco, New York and the Atlas game: roads, highways, ramps, bridges, buildings, traffic, trees, ships, all effects, weather, sea waves, etc...” Check mapped urban data, aerial imagery, vegetation, moving traffic, lit streets, animated water and river vessels, weather and effects; assess visual limits.
S3. “The Eifel tower, the arc de triomphe, airports with air traffic, etc. You can reuse some models like the ships, passenger planes, helicopters, etc.” Verify Eiffel Tower, Arc de Triomphe, Notre-Dame, Louvre, Seine bridges, CDG, Orly and Le Bourget with traffic.
S4. “Like San Francisco and New Yourk, it has to have a built in area and then the rest you get online as you move...” Check no-network launch, bundled 51.5 km square, edges, cache and online extensions.
S5. “Also, remember to use blender mcp to create any 3d model you need. (like bridges, momuments, highway ramps, etc)” Use local Blender MCP for bespoke models; otherwise use map data and existing assets.
## Tasks
- T1 S1,S4 inline: projection and shared geography; in progress.
- T2 S2,S4 delegated: offline survey, terrain and streamed edges; pending. Independent parallel work unit, scenery/paris/terrain and world source.
- T3 S2,S3,S5 delegated: Blender MCP landmarks, bridges and ramps; pending. Independent parallel model unit.
- T4 S2,S3 delegated: regional airport layouts, traffic and grading; pending. Independent parallel airport unit.
- T5 S1–S5 inline: Seine navigation, globe, flight, local map, HUD and shared integration; pending.
- T6 S1–S5 delegated: independent verification, shared city contracts (risk 3) and streaming worker lifetime (risk 4); pending.
## Log
L1. ok, now lest implement a new city: Paris. It has to have the same level of detail as San Francisco, New York and the Atlas game: roads, highways, ramps, bridges, buildings, traffic, trees, ships, all effects, weather, sea waves, etc... The Eifel tower, the arc de triomphe, airports with air traffic, etc. You can reuse some models like the ships, passenger planes, helicopters, etc. Like San Francisco and New Yourk, it has to have a built in area and then the rest you get online as you move... Also, remember to use blender mcp to create any 3d model you need. (like bridges, momuments, highway ramps, etc)
L2. 2026-12-20: “yes” to anonymous public HTTPS downloads from IGN France, OpenStreetMap, OpenFreeMap, AWS elevation tiles and OurAirports. No credentials. Sample IGN, AWS and OpenFreeMap requests succeeded. Assumption: z12 tiles Rect2i(2071,1405,8,8), center (2075,1409), width 6437 m. Reserve airport and landmark footprints before compiling.
