# Graphics and cinematic replay
Branch feat/graphics-and-replay from a83a9af. Local work units, ask-on-risk, forecast ~680 authored lines.
Tests: isolated XDG_DATA_HOME, godot --headless -s tests/<name>.gd and fixed-rate Vulkan captures.

## Specs
S1. "Dynamic resolution targeting 60 FPS." Check initial 60 target, manual limits and sustained overload/recovery.
S2. "More detailed terrain near the aircraft." Check low passes and remote cameras, preserve collision.
S3. "Improved shadows and reflections." Check quality tiers and rendered light on scenery.
S4. "Cinematic replay export." Check playable video, clean frames, timeline and cancellation.

## Tasks
T1 S1 delegated, done 678562b: adaptive feedback and settings, parallel independent unit.
T2 S2 delegated, done a834607: terrain detail and focus, parallel independent unit.
T3 S3 delegated, done 0602cc4: quality-scaled lighting, parallel independent unit.
T4 S4 inline, done 407936d: export current replay or highlight cut and return to replay.
T5 S1–S4 integration inline and delegated long suite, done through 407936d.

## Log
L1. lets implement this one now:
### Graphics and performance

- Dynamic resolution targeting 60 FPS.
- More detailed terrain near the aircraft.
- Improved shadows and reflections.
- Cinematic replay export.
L2. Existing adaptive budget defaults off, terrain tracks camera alone and replays are in-memory. Keep explicit user settings. Assume a local, silent movie without external runtime dependencies.
L3. S1–S3: initial failures for first launch/overload, missing aircraft focus and near cascade spacing. Settings, fronts, benchmark, relief, terrain, sky_live, lighting, immersion and harbor passed headless. Integrated jet focus after reproducing failure in encore; encore passed. Vulkan harbor reflection probe passed.
L4. S4: export key failed before implementation. Headless stream and Vulkan cancellation, HUD, paused highlight and return-to-flight checks passed. ffprobe decoded 30 frames from 0.5 s at half speed, 1280×720. Initial review assessment medium, under_budget. Risk: none (no existing file format or shared contract changed).
L5. T1 678562b: medium, under_budget (review not due), 137 cumulative authored lines.
L6. T2 a834607: medium, under_budget (review not due), 296 cumulative authored lines.
L7. T3 0602cc4: medium, under_budget (review not due), 427 cumulative authored lines.
L8. T4 407936d: medium, under_budget (review not due), 739 cumulative authored lines.
L9. 91/91 headless checks exited 0; showflight warned of two leaked ObjectDB instances on exit. Vulkan settings, harbor and export passed on Radeon 860M. At 1280×720, fixed-scale median/p95 ms: Golden Gate 13.19/15.03, Downtown 14.75/16.41, SFO 8.72/9.45, rain 10.33/10.92. Benchmarks ran alongside other tests.
L10. Live GPU probe: 3840×2160 clouds trimmed from 30 to 16 samples, scale dropped to 80% with GPU time still 40.3 ms. At 1280×720 on a lighter route the scale recovered to 85%. Target is not a guarantee. Local delivery only.
