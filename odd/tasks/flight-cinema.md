# Flight cinema — visual immersion in Bay Flight
Branch: feat/flight-cinema from 79cb241 • ask-on-risk, ~1750 authored changed lines plus the existing exterior • local only.
Checks: Godot 4.8 headless tests, rendered captures and GPU flybys. Assumption: retain existing arcade handling, unarmed artwork, offline play and direct flight starts.
## Specs
S1. "Dynamic canopy reflections of clouds, terrain and sunlight." "Animated pilot with head movement and subtle body motion." "Rotating wheels, suspension compression and independently animated gear doors." "Subtle wing flex during turns." "More realistic surface weathering, scratches and recessed panel lines."
S2. "Volumetric-looking exhaust with turbulent heat distortion." "Airflow condensation that wraps around the wings instead of flat transparent sheets." "Persistent, wind-dispersed vapor trails." "Subtle camera vibration and inertia based on speed."
S3. "Moving cloud shadows across the aircraft and landscape." "Higher-resolution terrain around the main flight routes." "Dynamic reflections on the bay." "More detailed ground scenery for low-altitude flights."
S4. "Cinematic hangar with an interactive aircraft inspection camera." "Dramatic startup sequence." "Additional cinematic flyby cameras."
## Tasks
T0 S1 inline • preserve existing tested model as required base for rig changes; pending
T1 S1 + S3 aircraft shadow • delegated parallel model, materials and animation unit; in progress
T2 S2 except camera • delegated parallel exhaust and airflow unit; in progress
T3 S3 scenery • delegated parallel terrain, water and landscape unit; in progress
T4 S4 + S2 camera • inline shared main/UI orchestration, hangar, startup, shots and camera response; in progress
T5 S1–S4 inline integration and final verification (delegate full suite); pending
## Log
L1. "Go ahead and implement all of them" — 2026-12-16, accepting the preceding four groups verbatim above.
L2. The existing locally generated exterior, Blender snapshot and tests are the foundation for this work. Preserve them in a dedicated local work unit before evolving the same meshes.
