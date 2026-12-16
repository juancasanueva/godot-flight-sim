# Pacific Flight — six accepted upgrades
feat/bay-flight, ask-on-risk, ~2900 authored lines forecast. Godot 4.8 headless checks and Vulkan fly-throughs.
## Specs
S1. "More recognizable San Francisco": "Detailed Alcatraz Island, Bay Bridge and Ferry Building." "Fisherman's Wharf, marinas, piers and port cranes." "Moving traffic throughout the city, not just the bridge." "Higher-resolution aerial imagery near landmarks."
S2. "Next-generation weather": "Multiple volumetric cloud layers at different altitudes." "Sunbeams penetrating cloud gaps." "Rain, thunderstorms and distant lightning." "Continuous day/night transitions instead of fixed presets."
S3. "Fully 3D cockpit": "Replace the current 2D instrument panel with a modeled interior." "Transparent canopy with reflections, scratches and sun glare." "Free-look camera and subtle head movement."
S4. "Cinematic aircraft visuals": "Improved metallic materials and surface weathering." "Animated exterior details." "Navigation lights and strobes." "More realistic condensation and atmospheric effects."
S5. "Living airports": "San Francisco International Airport (SFO)." "Detailed terminals, taxiways and runway lighting." "Animated civilian aircraft and ground vehicles." "Arcade takeoff and landing gameplay."
S6. "Cinematic camera system": "Automatic flyby cameras." "Replay mode." "Photo mode with adjustable time, weather and focal length."
S7. "60 FPS performance target on your Radeon 860M." Measure wall-clock timings, not guaranteed frame rate.
## Tasks
- T1 S1 — delegated complete: independent landmarks, imagery, traffic; f5e43c5.
- T2 S2 — delegated complete: independent atmospheric rendering and weather; ad1a883.
- T3 S3/S4 — delegated complete: independent interior and jet presentation; 10f6b2e.
- T4 S5 — inline complete: south map extension and SFO modeling; 1e8599f.
- T5 S5 — inline complete: runway gameplay and routes; 3dda723.
- T6 S6 — inline complete: cinematic modes and integration; 6226c14.
- T7 S7 — inline complete: combined checks, captures and timing; c988f7a.
## Log
L1. Go ahead and implement all of them
L2. Specs quoted from accepted proposal. Baseline 99ac2d9. Three disjoint multi-minute units run in parallel. Parent owns scene, inputs, HUD, integration, commits and tests. Original unarmed arcade presentation only. Local, no publishing. Existing .atl/ unrelated.
L3. T1 RED missing coast, GREEN isolated headless and Vulkan waterfront; parent reran 3,572-car check. Kept Blender geometry and its traffic lane metadata together to match the runtime lookup. RDD medium/under_budget; 869 cumulative changed lines incl metadata. Risk: none.
L4. T2 RED missing clock and weather, GREEN weather, sky and integrated Pacific. Parent reran clock checks and inspected storm render. Shared two-layer march and weather bindings kept together. RDD medium/under_budget; 1381 cumulative changed lines incl metadata. Risk: none.
L5. T3 RED missing physical displays and trim, GREEN cockpit, airframe, living, integrated free look. Parent reran airframe and inspected rendered displays. Mesh, instrument mapping, materials and tests kept in sync. RDD medium/under_budget; 2091 cumulative changed lines incl metadata. Risk: none.
L6. T4 RED missing field and endpoint rounding, GREEN airport, runway leveling, terminal, lighting and vehicle checks. Inspected GPU previews. Kept DEM and authored art with projection code and generated import sidecars. RDD medium/under_budget; 2781 cumulative changed lines incl metadata. Risk: none.
L7. T5 RED missing mode and landing drift; corrected heading sign and horizontal alignment. GREEN runway, cinema, Pacific, scene including ground roll, lift-off, assisted stop, hard contact and reset. RDD medium/under_budget; 2933 cumulative changed lines incl metadata. Risk: none.
L8. T6 RED missing replay/flyby/lens and missing saved PNG; GREEN cinema headless and Vulkan, isolated XDG_DATA_HOME save check and visual comparison of photo with/without controls. Separate proxy keeps live flight state untouched. RDD medium/under_budget; 3270 cumulative changed lines incl metadata. Risk: none.
L9. T7 fresh import and 17 headless checks passed, parent reran Pacific. Vulkan Pacific, scene, cinema and living passed. Dummy audio, not auditioned. Final Radeon 860M 1280×720 TAA 150-frame median/p95 ms: Gate 9.31/10.27, downtown 8.99/10.03, SFO 6.68/7.73. Controlled sample, not universal FPS. Original art/benchmarks use render inspection and observed timings rather than arbitrary RED thresholds. No public CLI changes. Local links and git diff --check passed. RDD medium/under_budget; 3387 cumulative changed lines incl metadata. Risk: none.
