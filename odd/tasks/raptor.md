# F-22 Raptor — feat/f22-raptor
Optional local aircraft; offline Blender and Godot headless tests, then rendered inspection.
Delivery: ask-on-risk, forecast ~550 authored lines. Parent owns commits. No publishing.
## Specs
S1 “Lets do anothe aircraft, the F22 here /home/juancasanueva/Downloads/f-22_raptor_-_fighter_jet_-_free.glb” — Verify that this model can be selected in the hangar and flown, using the existing fleet conventions. Assumption: clean configuration as supplied.
## Tasks
T1 S1 delegated, done e610c06: offline model conversion, credit, native rig and geometry test. Independent Blender unit.
T2 S1 delegated, done 7c2aef7: fleet, hangar, flight systems and runtime tests. Independent Godot unit; shared registry and effects, risk item 3.
T3 S1 inline, done 7c2aef7: seam check, rendered inspection and docs; delegated suite and independent item 3 verification.
## Log
L1 Lets do anothe aircraft, the F22 here /home/juancasanueva/Downloads/f-22_raptor_-_fighter_jet_-_free.glb
L2 Base 2c26eb5. Parallel disjoint work. Contract: Raptor, F-22, Raptor, models/local/raptor.glb. Source mesh raw xyz to Godot (.0996*y, .043335-.0996*z, 4.02861-.0996*x), tire floor -2. Root RaptorBody (single paint), RaptorCanopy, RaptorFrame, RaptorDeck, RaptorClosed, Pilot, Helmet, standard gear roots. Optional additional details. No remote operations or changes to original. Local output ignored.
L3 T1: required model test failed before conversion, then passed after offline Blender export and Godot import, including parent rerun. Original three texture hashes retained. Fork and lamps moved together to ground the nose tire. Risk: none.
L4 T1: 280 authored lines, medium under_budget (committed-only excluding concurrent T2 test). T2: missing registration RED, then required Raptor, aircraft_live, mechanics, canopies, wing_panels, airbrakes and nozzle GREEN. Parent Vulkan run passed; inspected eight captures from hangar through digital cockpit. Selector output, errors and exit matched baseline.
L5 T3: 100/100 headless tests passed, excluding GPU flight and performance benchmarks per README. Existing showflight shutdown warning. Independent verifier passed S1 with 11 aircraft, no Raptor and only the bundled Falcon plus Raptor. Added the transition probe to the runtime test and reran all three configurations successfully. Risk: item 3 (shared fleet, controls and shader paths).
L6 7c2aef7: 559 net authored changed lines through T3. Shared behavior triggered review (item 3); consent granted. Readability and reliability approved the two-commit range. Acknowledgement consumed the review authority. Non-blocking follow-ups: check canopy rotation and throttle-dependent plume dimensions directly, and share the explicit flat-nozzle flag between shaders.
L7 S1 complete locally. Converted model and textures remain outside Git. No publication requested.
