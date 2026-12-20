# New York destination — feat/new-york
Goal: a second offline-first city. Local feature commits; ask-on-risk publication, estimated >2,000 authored lines plus generated data. Baseline 2e382e3b57f2b27e08dc795d76fc8f9c03b3cd97.
Checks: Godot 4.8 headless focused scripts, SF regressions, private Vulkan views. No publishing.
## Specs
S1. “ok, now lest implement a new city: New York.” Enter from the globe, change back, provide local routes/maps; retain San Francisco.
S2. “It has to have the same level of detail as San Francisco and the Atlas game: roads, highways, ramps, bridges, buildings, traffic, trees, ships, all effects, weather, sea waves, etc...” Check real urban data, textures, moving traffic, illuminated streets, sea/sky, effects and wildlife/air/ship activity, plus recognizable city-specific geometry; assess gaps visually.
S3. “The status of liberty, airports with air traffic, etc. You can reuse some models like the ships, passenger planes, helicopters, etc.” Verify Liberty Island, JFK, LaGuardia and Newark with traffic, runway gameplay, lighting and harbor life.
S4. “Like San Francisco, it has to have a built in area and then the rest you get online as you move...” Check no-network launch and real data in the bundled core, edge addressing, offline/cache/online mode and SF regression tests.
S5. “yes. Also, remember to use blender mcp to create any 3d model you need. (like bridges, statue of liberty, highway ramps, etc)” Use Blender MCP for bespoke models; geometry from real map data and reuse of existing assets otherwise. Authorized anonymous HTTPS public data downloads: USGS, OpenStreetMap/Geofabrik, OpenFreeMap, Mapzen/AWS, NYC Open Data and FAA. No other transfers or authenticated sessions.
## Tasks
- T1 S1,S4 inline: shared coordinates and scene contract; in progress.
- T2 S2,S4 delegated: offline terrain, buildings, streets/traffic, trees, streaming and lighting; planned.
- T3 S2,S3,S5 delegated: Blender MCP landmarks including Statue, bridges and ramps; planned.
- T4 S2,S3 delegated: playable regional airports with flight traffic; planned.
- T5 S1–S5 inline: city selection, gameplay, ocean, harbor life, weather, maps and integration; planned.
- T6 S1–S5 delegated: independent verification for shared projection/flight and streaming contracts and integration regressions; planned.
## Log
L1. ok, now lest implement a new city: New York. It has to have the same level of detail as San Francisco and the Atlas game: roads, highways, ramps, bridges, buildings, traffic, trees, ships, all effects, weather, sea waves, etc... The status of liberty, airports with air traffic, etc. You can reuse some models like the ships, passenger planes, helicopters, etc. Like San Francisco, it has to have a built in area and then the rest you get online as you move...
L2. 2026-12-20: yes. Also, remember to use blender mcp to create any 3d model you need. (like bridges, statue of liberty, highway ramps, etc)
L3. Assumption: use z12 XYZ Rect2i(1203,1537,7,6), origin at tile boundary (1206,1540), 7420 m/tile. Three independent parallel work units have disjoint edit surfaces and focused tests. Integration belongs to the parent. User authorized anonymous public data downloads; initial USGS, Mapzen and OpenFreeMap samples responded.
