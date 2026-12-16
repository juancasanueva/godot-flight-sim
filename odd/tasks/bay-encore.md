# Bay immersion — an offline San Francisco flight
Branch: feat/bay-immersion from 3d3e0ea • ask-on-risk, ~2100 authored lines • local only.
Runner: Godot 4.8 headless focused scripts, rendered captures and flight benchmarks. Assumptions: retain arcade gameplay, unarmed artwork, local data and existing controls.
## Specs
S1. "Higher-resolution aerial imagery along flight corridors." "Detailed landmark models, including Oracle Park and the Palace of Fine Arts." "Building courtyards, realistic glass façades and rooftop architecture." "Detailed intersections, sidewalks, parked cars and street furniture." Use the best available local imagery; disclose coverage limits.
S2. "Volumetric clouds you can physically fly through." "Dynamic weather fronts transitioning across the Bay." "More realistic atmospheric haze and distant mountain silhouettes." "Wet streets reflecting city lights during rain."
S3. "More detailed cockpit materials, switches and instruments." "Animated flight-control surfaces." "Dynamic cockpit shadows and canopy imperfections." "More convincing engine audio, including distant flyby sounds."
S4. "Replay recording weather, traffic and aircraft effects together." "Cinematic camera paths with smooth transitions." "Automatic highlight reels." "A dedicated graphics benchmark with repeatable scenarios."
S5. "Distance-based scenery streaming." "Gradual transitions between detail levels." "GPU-budgeted cloud rendering."
## Tasks
T1 S1 + S5 streaming/LOD • delegated independent scenery unit, headless district checks and render; complete 1568462 (medium, under_budget)
T2 S2 + S5 cloud budget • delegated independent weather unit, headless cloud checks and render; complete afac4ac (medium, under_budget)
T3 S3 • delegated independent cockpit/exterior/audio unit, headless and render checks; complete 2b6c130 (medium, under_budget)
T4 S4 replay and reels • inline shared game integration, timeline tests; complete 9c27ce9 + 481d095 (medium, under_budget)
T5 S4 benchmark • inline repeatable graphics benchmark and performance check; complete 7e3ccbd (medium, under_budget)
T6 S1–S5 • inline integration + delegated large suite; complete 5a9b910 (medium, under_budget)
## Log
L1. "Go ahead and implement all of them" — 2026-12-16, accepting the five groups quoted above.
L2. T1–T3 are parallel multi-file work units with disjoint surfaces. Parent owns shared integration and git. Revert each local unit with its corresponding tests and docs. No new remote assets or publishing.
L3. T4: tests/encore.gd RED on weather, traffic, wake, clip selection and path checks. Isolated GREEN plus director and cinema; combined test pending weather integration. T5 begins.
L4. T2: 402 cumulative lines. fronts RED → GREEN; weather, sky, atmosphere, immersion, settings, Vulkan and parent fronts passed. Isolated moving precipitation from the existing wind and runway band to retain the handling contract. No public setting or API breaks.
L5. T1: 870 cumulative lines. neighborhoods RED → GREEN; parent and Vulkan plus terrain, districts, habitat, buildings checks passed. Includes 111 open courtyard blocks. Ultra holds eight local pages at up to 1.89 m/texel; not a new survey.
L6. T3: 1,265 cumulative lines. showflight RED → GREEN; parent and Vulkan plus rig, pilot, cockpit, airframe and finish passed. Synth audio signal tested without speakers.
L7. T4: 1,602 cumulative lines. Combined headless and Vulkan encore passed. Shared scene recording restores lighting, precipitation, traffic, gear and existing vapor trails; the original instant replay remains available.
L8. T5: 1,865 cumulative lines. Shift+F2 RED → GREEN; headless guard rejected rendering without a display and Vulkan ran four passes. Locked scenery time and deferred viewport reporting after seeing the bootstrap size. T6 will rerun the GPU command and full suite.
L9. T6: all 44 tests and CLI graphics benchmark passed. Extra exit probes caught stale wind, loss of a pending rumble and playback ignoring a changed date. T4 reopened for bounded correction.
L10. T4 correction at 1,926 cumulative lines. replay_resume RED → GREEN. Rechecked encore and benchmark. Independent replay_resume and clocks recheck confirmed recorded sunlight, live calendar, wind and thunder. Existing wind band preserved.
L11. 1,948 cumulative additions/deletions through the captures. All 44 original + new suite scripts passed before the correction, followed by three focused passes (including the new 45th script) and independent recheck. Fixed 1280×720 Balanced route p95: Gate 12.37 ms, downtown 13.02, SFO 8.65, rainy dusk 10.84. The separate CLI benchmark ran at compositor-selected 994×1093; cloud p95 27.13 ms. Inspected Vulkan cockpit, deck, landmarks, highlights. No publication. Risk: none (preserved handling, profiles, and bindings; no shared API breaks).
