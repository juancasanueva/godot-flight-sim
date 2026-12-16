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
T1 S1 + S5 streaming/LOD • delegated independent scenery unit, headless district checks and render; active
T2 S2 + S5 cloud budget • delegated independent weather unit, headless cloud checks and render; active
T3 S3 • delegated independent cockpit/exterior/audio unit, headless and render checks; active
T4 S4 replay and reels • inline shared game integration, timeline tests; active
T5 S4 benchmark • inline repeatable graphics benchmark and performance check; pending
T6 S1–S5 • inline integration + delegated large suite; pending
## Log
L1. "Go ahead and implement all of them" — 2026-12-16, accepting the five groups quoted above.
L2. T1–T3 are parallel multi-file work units with disjoint surfaces. Parent owns shared integration and git. Revert each local unit with its corresponding tests and docs. No new remote assets or publishing.
