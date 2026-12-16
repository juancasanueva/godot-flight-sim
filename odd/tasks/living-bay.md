# Living Bay — eight visual upgrades and measured frame times
Branch feat/bay-flight, ask-on-risk, ~2100 authored lines forecast. Godot 4.8 headless checks and Vulkan fly-throughs.
## Specs
S1. "Higher-resolution terrain geometry and natural cliff faces" — compare relief, terrain shadows and collision at Golden Gate.
S2. "Dynamic ocean, shoreline foam and reflections" — currents, breaking waves and nearby scenery in the water.
S3. "Volumetric marine fog rolling through Golden Gate" — inspect depth and motion.
S4. "Animated traffic, ferries and ships with wakes" — inspect moving scenery around the bay.
S5. "Cinematic lighting, atmospheric depth and color grading" — inspect lighting presets.
S6. "Detailed cockpit with working flight instruments" — fictional, unarmed arcade gauges reflect flight state.
S7. "Night flying with illuminated buildings and streets" — inspect the city after dark.
S8. "Camera inertia, heat distortion and condensation trails" — include "Subtle camera vibration, dynamic field of view, wind noise and environmental movement".
S9. "Introduce progressive levels of detail and measure frame times before increasing scenery density further." Use a "low-altitude flight through Golden Gate" as the benchmark.
## Tasks
- T1 S1/S9 — delegated complete: independent terrain and LOD; bf3ac0c.
- T2 S2/S4 — delegated complete: independent ocean, marine traffic and road traffic; 0f7c598.
- T3 S6 — delegated complete: independent cockpit art and instruments; cb28576.
- T4 S3/S5/S7 — inline complete: weather, lighting and city; 0416e78.
- T5 S8/S9 — inline complete: camera, speed effects, flight harness and integration; 6714878.
## Log
L1. Go ahead and implement all of them
L2. Specs quoted from the immediately preceding agreed proposal. Baseline 866188d. Three independent multi-minute work surfaces in parallel; parent owns shared scene, integration, checks and Git. Existing .atl/ untouched. Local only.
L3. T1 relief RED → GREEN; terrain/buildings passed, parent reran relief. Vulkan flyby median/p95 ms: baseline 7.45/8.46, LOD before density 6.45/7.34, with 3.77 m inset 8.05/9.40. 401 changed lines incl metadata. RDD medium under_budget. Risk: none.
L4. T2 harbor RED → GREEN, parent reran harbor; inspected Vulkan wake, foam and bridge previews. Six moving boats and 192 cars; approximate reflections and decorative traffic. 481 changed lines incl metadata; 882 running. RDD medium under_budget. Risk: none.
L5. T3 instrument tests RED → GREEN; parent reran cockpit and inspected the flight display. Flight view toggle connects in T5. 325 changed lines incl metadata; 1,207 running. RDD medium under_budget. Risk: none.
L6. T4 RED: missing route, fog and night. GREEN: lighting test and Vulkan day/night, fog/clear pairs. Adjusted density after initial bridge occlusion. 15,294 selected DataSF street segments; placement of light pools is artistic. 294 changed lines incl metadata; 1,501 running. RDD medium under_budget. Risk: none.
L7. T5 RED → GREEN for view, lens and HUD. Godot 4.8 headless import + flight, terrain, buildings, relief, harbor, cockpit, sky, scene, lighting, living passed. Vulkan scene/harbor/living checks and integrated renders passed; rechecked living and scene after cockpit HUD correction. Final same-harness HUD-off 150-frame 1280x720 flyby on Radeon 860M: 866188d median/p95 7.43/8.52 ms vs combined 9.67/11.00 ms. Wind playback state checked with Dummy, not auditioned. No public CLI changes. 268 changed lines incl metadata; 1,769 across five work units. RDD medium under_budget. Risk: none.
