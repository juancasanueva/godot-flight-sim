# Cape Town — feat/cape-town
Fifth offline-first city. Base 21e14f2fcff8b258b01d53c3ccb740326ed3cc78. Local work units, ask-on-risk, ~1900 authored lines plus generated data.
Godot 4.8 headless checks and Wayland renders; Blender MCP. No publishing.
## Specs
S1. “ok, now lest implement a new city: Cape Town.” Check globe, selection, flight, local navigation and return to picker.
S2. “It has to have the same level of detail as San Francisco, Paris, Rio, NY and the Atlas game: roads, highways, ramps, bridges, buildings, traffic, trees, ships, all effects, weather, sea waves, etc...” Check real mapped relief, streets, buildings, traffic, trees, lighting, shipping, ocean and weather. Assess visual limits.
S3. “The DHL Stadium, Castle of Good Hope, Table mountain Cable car, airports with air traffic, etc. You can reuse some models like the ships, passenger planes, helicopters, etc.” Check landmark siting, moving cableway, airport operations and local traffic.
S4. “Like San Francisco, it has to have a built in area and then the rest you get online as you move...” Check offline pack and online/cache coverage across boundary.
S5. “Also, remember to use blender mcp to create any 3d model you need. (like bridges, castle, stadium, highway ramps, etc)” Use local Blender MCP for bespoke models; reuse existing assets and mapped terrain generation.
## Tasks
- T1 S1,S4 inline: projection and bounds, active, commit pending.
- T2 S2,S4 delegated parallel: terrain, photos, district pack, streaming; pending.
- T3 S2,S3,S5 delegated parallel: Blender MCP landmark kit, bridge/ramps and moving cableway; pending.
- T4 S2,S3,S5 delegated parallel: mapped airports, reuse existing planes/airport assets for traffic; pending.
- T5 S1–S5 inline: selector, harbor, tours, navigation, weather and flight integration; pending.
- T6 S1–S5 delegated: independent verification of shared destination behavior (risk 3) and integrated regressions; pending.
## Log
L1. ok, now lest implement a new city: Cape Town. It has to have the same level of detail as San Francisco, Paris, Rio, NY and the Atlas game: roads, highways, ramps, bridges, buildings, traffic, trees, ships, all effects, weather, sea waves, etc... The DHL Stadium, Castle of Good Hope, Table mountain Cable car, airports with air traffic, etc. You can reuse some models like the ships, passenger planes, helicopters, etc. Like San Francisco, it has to have a built in area and then the rest you get online as you move... Also, remember to use blender mcp to create any 3d model you need. (like bridges, castle, stadium, highway ramps, etc)
L2. 2026-12-21 “run the game while you work” — launched. “yes” to anonymous public HTTPS downloads from OpenFreeMap, OpenStreetMap, AWS, Sentinel-2, EOX and OurAirports. No credentials. Assume 6×6 z12 tiles centred at (2259,2459), 48.7 km square. T2–4 have separate data, landmark and airport surfaces; settle reserves before baking.
