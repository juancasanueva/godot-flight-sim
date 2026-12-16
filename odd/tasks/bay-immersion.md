# Bay Immersion — seven accepted upgrades
feat/bay-flight, ask-on-risk, ~3100 authored lines forecast. Godot 4.8 headless checks and Vulkan fly-throughs.
## Specs
S1. "Photorealistic weather": "Raindrops sliding across the canopy with airspeed." "Wet runways, puddles and reflected airport lights." "Water spray during takeoff and landing." "Wind gusts, turbulence and moving weather fronts." "Visibility changes when entering clouds."
S2. "Higher-fidelity terrain": "Individual trees with multiple levels of detail." "Grass, rocks and beach vegetation at low altitude." "Detailed highways, intersections and elevated roads." "Higher-resolution aerial imagery streamed from a local cache."
S3. "More realistic ocean": "Breaking waves along the coastline." "Reflections of buildings, ships and bridges." "Persistent ship wakes and directional currents." "Different water colors depending on depth."
S4. "Cinematic rendering": "Automatic exposure adaptation." "Subtle motion blur and lens flare." "Improved ambient occlusion and contact shadows." "Atmospheric perspective that changes with altitude." "Selectable graphics quality presets."
S5. "Immersion and sound": "Richer engine audio and Doppler effects." "Cockpit sound insulation." "Wind buffeting and runway vibration." "Gamepad and joystick support." "Civilian airport radio ambience."
S6. "A living world": "Civilian air traffic following scheduled routes." "Helicopters, sailboats and coastal wildlife." "Dynamic building illumination throughout the evening." "Traffic responding to intersections and time of day."
S7. "Gameplay": "Landing challenges with scoring." "Sightseeing routes with checkpoints." "Flight statistics and personal records." "An interactive world map with selectable starting positions."
S8. "a rainy sunset landing at SFO" — exercise the combined scene and measure frame times.
## Tasks
- T1 S1/S4 — delegated complete: independent weather and rendering; 1592dd7.
- T2 S2 — delegated complete: independent terrain, vegetation and roads; 8a85746.
- T3 S3/S6 — delegated complete: independent ocean and moving world; 0e3ca64.
- T4 S5 — inline complete: audio and input; d6fb8f8.
- T5 S7 — inline complete: challenges and records; f6670ce.
- T6 S7 — inline complete: interactive flight map; 1b8281d.
- T7 S8 — inline complete: scene integration, captures and benchmarks; d9bf497.
## Log
L1. Go ahead and implement all of them
L2. Specs quoted from accepted proposal. Baseline c3b9e68. Parallel multi-minute units have disjoint surfaces, parent owns shared main, HUD, integration, commits and checks. Original unarmed arcade presentation. Local commits only; existing .atl/ unrelated.
L3. Pilot checks RED then GREEN in isolated Godot; axis, button and sound mix tests use synthetic input and dummy audio, not physical hardware. RDD medium/under_budget; 380 cumulative changed lines incl metadata. Risk: none.
L4. Activity checks RED then GREEN; existing scene and living tests passed. Completed activities append results in a new local directory. RDD medium/under_budget; 631 cumulative changed lines incl metadata. Risk: none.
L5. Chart failed on missing map pause, passed on headless and Vulkan after implementation. Replaced missing ocean photography with depth shading and checked the tour map capture. RDD medium/under_budget; 998 cumulative changed lines incl metadata. Risk: none.
L6. Immersion failed before presentation, passed in isolation and integrated, including parent rerun. Rainy dusk GPU landing shows droplets, reflections and spray. Weather, tests and shader dependencies stay together beyond the advisory slice size. RDD medium/under_budget; 1479 cumulative changed lines incl metadata. Risk: none.
L7. Five missing habitat behaviors RED; habitat/relief/terrain GREEN, parent reran habitat. Includes generated metadata and 36 offline USGS pages with their shared material and terrain budget. No network use at runtime. RDD medium/under_budget; 3683 cumulative changed lines incl metadata. Risk: none.
L8. Missing BayLife RED; tides, airport, waterfront and harbor GREEN, parent reran tides. Shared daily animation and water reflections tested and delivered together; reflections are proxies. RDD medium/under_budget; 4471 cumulative changed lines incl metadata. Risk: none.
L9. Combined arrival RED without integration; GREEN including crosswind drift, quality, synthetic controller, touchdown, spray, stop and one saved result. Clean import + 24/24 headless via delegated long suite, parent reran arrival. Vulkan scene, chart, living, Pacific, cinema (photo save) and dusk landing passed. Balanced 720p median/p95 ms: Gate 9.87/10.83, downtown 9.21/9.76, SFO 7.01/7.68, rainy dusk 7.24/8.86. Local guide links OK. About 2864 authored lines excluding generated metadata and this log. No publish requested. RDD medium/under_budget; 4583 cumulative changed lines incl metadata. Risk: none.
