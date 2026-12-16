# Bay Detail — San Francisco low-altitude upgrade
feat/bay-flight, ask-on-risk, ~3900 authored lines forecast. Godot 4.8 headless checks and Vulkan captures.
## Specs
S1. "Photorealistic San Francisco" — "Higher-resolution building facades and reflective glass." "Detailed rooftops, HVAC equipment, balconies and terraces." "Victorian houses with district-specific architecture." "More handcrafted landmarks using Blender." "Detailed streets, sidewalks, intersections and parked cars."
S2. "Next-generation atmosphere" — "Realistic San Francisco fog rolling through the Golden Gate." "Location- and date-based sun positioning." "More detailed volumetric clouds with self-shadowing." "Localized rain showers visible from a distance." "Rainbows and atmospheric optical effects."
S3. "Better aircraft visuals" — "4K PBR textures and normal maps." "Animated control surfaces." "Dynamic canopy reflections." "More detailed cockpit geometry and materials." "Multiple selectable liveries."
S4. "More realistic landscapes" — "Higher-resolution elevation data around the Bay." "Dense forests with varied tree species." "Rocky cliffs, sandy beaches and shoreline foam." "Detailed parks, golf courses and vegetation."
S5. "Living airport" — "Moving baggage carts and service vehicles." "Animated jet bridges." "Passenger aircraft taxiing between terminals." "More detailed hangars and terminal interiors."
S6. "Cinematic experience" — "Free-camera drone mode." "Replay timeline with scrubbing and slow motion." "Ground-based aircraft spotting cameras." "Configurable depth of field." "High-resolution screenshot mode."
S7. "Settings and performance" — "Proper graphical settings menu." "Configurable keybindings and controller sensitivity." "Dynamic resolution scaling." "FPS and GPU performance overlay." "Persistent user preferences."
## Tasks
- T1 S1 — delegated complete: independent city details, Blender and districts, tests/districts.gd; c55a550.
- T2 S2 — delegated complete: independent weather and calendar sky, tests/atmosphere.gd; adad529.
- T3 S3 — delegated complete: independent unarmed exterior and cockpit, tests/finish.gd; f2b8535.
- T4 S4 — delegated complete: independent terrain and coast, tests/landscape.gd; 1e38a99.
- T5 S5 — delegated complete: independent airport activity, tests/apron.gd; 71d6f8f.
- T6 S6 — delegated complete: camera modes and captures, tests/director.gd; 4fc6a46.
- T7 S7 — inline complete: settings, remapping, diagnostics, tests/settings.gd; 0377de5.
- T8 S1–S7 — inline complete: integrate modes, update F1 guide and verify complete build; 372ca17.
## Log
L1. Go ahead and implement all of them
L2. Accepted proposal quoted above. Baseline a755793 plus existing uncommitted F1 controls (retain with settings work); .atl/ unrelated. Separate multi-minute features in two disjoint writer batches; parent owns shared flight main, HUD, controls, integration, checks and git. Local only. Keep the simulator offline and arcade-style. Visual approximations, not survey or operational models.
L3. T1/T2/T4 focused tests and parent spot checks passed in isolation. T2 shared precipitation concern: retain the existing rain_at for gusts and runway simulation; separate visual shower cells and recheck. T3/T5/T6 begin as disjoint units.
L4. Districts RED to GREEN; Blender MCP exported original kit, buildings and scene passed. Parent reran districts with 9236 parked cars and 1218 Victorian instances. Optional MeshOptimizer unavailable; GLB import passed. RDD medium/under_budget; 528 cumulative changed lines incl metadata. Risk: none.
L5. Atmosphere RED to GREEN. Reproduced gust change and restored original rain_at, keeping visual cores in shower_at. No remaining shared handling change. Parent ran atmosphere, immersion, weather and immersion_flight successfully. RDD medium/under_budget; 877 cumulative changed lines incl metadata. Risk: none.
L6. Landscape RED to GREEN; relief, habitat, terrain and four GPU views passed. Parent reran landscape. Expanded packed DEM, vegetation and shader sampling delivered together to preserve alignment. RDD medium/under_budget; 1283 cumulative changed lines incl metadata. Risk: none.
L7. Settings missing then GREEN, date preview RED then GREEN. Vulkan showed GPU timing; checked F1, chart, pilot, cinema and rainy flight in scratch. Includes prior uncommitted F1 reference and tests as part of live remapping, hence larger than advisory unit. F2 saves a new local preference profile only on Apply. RDD medium/under_budget; 2080 cumulative changed lines incl metadata. Risk: none.
L8. Finish RED to GREEN. Parent reran finish; airframe and cockpit passed. Isolated animated assembly from the original bridge exporter and rebuilt via offline Blender MCP: jet identical to tested GLB; old and revised bridge exports byte-identical. No shared exporter change remains. RDD medium/under_budget; 2455 cumulative changed lines incl metadata. Risk: none.
L9. Apron RED to GREEN. Airport, runway, tides and five Vulkan views passed. Parent reran apron. Four docking bridges and two scripted taxi loops run independently of player motion. RDD medium/under_budget; 2933 cumulative changed lines incl metadata. Risk: none.
L10. Director RED to GREEN. Parent reran director. Vulkan confirmed native and true 2x output and clean cancellation. Connected shared settings to cinema, seasonal lighting and the four aircraft liveries. Controls updated. RDD medium/under_budget; 3374 cumulative changed lines incl metadata. Risk: none.
L11. Combined test RED for missing livery integration, then GREEN after menu and camera wiring. 33/33 headless in clean copy, parent reran bay_detail. Vulkan bay_detail, settings, director, cinema, districts, atmosphere, finish, immersion_flight passed. TAA Balanced at 720p, median/p95 ms: Gate 9.94/11.85, downtown 9.88/10.89, SFO 7.18/7.84, dusk 8.07/8.83. Local guide links checked. ~3300 authored changed lines excluding generated files. No push. RDD medium/under_budget; 3503 cumulative changed lines incl metadata. Risk: none.
