# Flight cinema — visual immersion in Bay Flight
Branch: feat/flight-cinema from 79cb241 • ask-on-risk, ~1750 authored changed lines plus the existing exterior • local only.
Checks: Godot 4.8 headless tests, rendered captures and GPU flybys. Assumption: retain existing arcade handling, unarmed artwork, offline play and direct flight starts.
## Specs
S1. "Dynamic canopy reflections of clouds, terrain and sunlight." "Animated pilot with head movement and subtle body motion." "Rotating wheels, suspension compression and independently animated gear doors." "Subtle wing flex during turns." "More realistic surface weathering, scratches and recessed panel lines."
S2. "Volumetric-looking exhaust with turbulent heat distortion." "Airflow condensation that wraps around the wings instead of flat transparent sheets." "Persistent, wind-dispersed vapor trails." "Subtle camera vibration and inertia based on speed."
S3. "Moving cloud shadows across the aircraft and landscape." "Higher-resolution terrain around the main flight routes." "Dynamic reflections on the bay." "More detailed ground scenery for low-altitude flights."
S4. "Cinematic hangar with an interactive aircraft inspection camera." "Dramatic startup sequence." "Additional cinematic flyby cameras."
## Tasks
T0 S1 inline • preserve existing tested model as required base for rig changes; complete 9bc1893 (medium, under_budget)
T1 S1 + S3 aircraft shadow • delegated parallel model, materials and animation unit; complete 2627f21 (medium, under_budget)
T2 S2 except camera • delegated parallel exhaust and airflow unit; complete 4392ed8 (medium, under_budget)
T3 S3 scenery • delegated parallel terrain, water and landscape unit; complete d2be012 (medium, under_budget)
T4 S4 + S2 camera • inline shared main/UI orchestration, hangar, startup, shots and camera response; complete cd02c80 (medium, under_budget)
T5 S1–S4 inline integration and final verification (delegated full suite); complete 1781d77 (medium, under_budget)
## Log
L1. "Go ahead and implement all of them" — 2026-12-16, accepting the preceding four groups verbatim above.
L2. The existing locally generated exterior, Blender snapshot and tests are the foundation for this work. Preserve them in a dedicated local work unit before evolving the same meshes.
L3. T4: tests/showroom.gd failed on missing hangar, then passed (GPU captures too); controls, cinema, director passed headless. Kept the shared shortcuts, isolated viewport and shot tests together (588 lines); cumulative 1,165 including pre-existing exterior and log.
L4. T3: bay_cinema RED → GREEN including SFO sun and imagery binding, route mesh spacing and traffic. Vulkan and headless checked, including parent recheck. Cumulative 1,534.
L5. T2: airflow RED → GREEN including wake advection and freeze, Vulkan checked; parent reran against the staged unit. Cumulative 1,880.
L6. T1: rig RED → GREEN, rolling/contact, pilot, flex and weather uniforms checked; Vulkan previews, parent import and rig test pass. Cumulative 2,275 additions + deletions across units. T5 integration begins.
L7. T5: 39/39 scripts passed at 2627f21, including 37 headless and two rendered checks. Parent repeated showroom headless and inspected the Vulkan hangar, startup, flyby and staged bank captures. Radeon 860M, Forward+, 1280×720, 150 samples per path: p95 frame time 13.30 ms Golden Gate, 13.13 downtown, 9.22 SFO, 9.96 rain at dusk. These are route samples, not a frame-rate guarantee. Linked two in-engine stills and the showroom command in README. Cumulative 2,278 additions + deletions through 1781d77. No publication. Risk: none.
