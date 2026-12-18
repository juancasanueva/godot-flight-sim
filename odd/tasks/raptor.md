# F-22 Raptor — feat/f22-raptor
Optional local aircraft; offline Blender and Godot headless tests, then rendered inspection.
Delivery: ask-on-risk, forecast ~550 authored lines. Parent owns commits. No publishing.
## Specs
S1 “Lets do anothe aircraft, the F22 here /home/juancasanueva/Downloads/f-22_raptor_-_fighter_jet_-_free.glb” — Verify that this model can be selected in the hangar and flown, using the existing fleet conventions. Assumption: clean configuration as supplied.
## Tasks
T1 S1 delegated, done: offline model conversion, credit, native rig and geometry test. Independent Blender unit.
T2 S1 delegated, active: fleet, hangar, flight systems and runtime tests. Independent Godot unit; shared registry and effects, risk item 3.
T3 S1 inline, pending: seam check, rendered inspection and docs; delegate suite and independent item 3 verification.
## Log
L1 Lets do anothe aircraft, the F22 here /home/juancasanueva/Downloads/f-22_raptor_-_fighter_jet_-_free.glb
L2 Base 2c26eb5. Parallel disjoint work. Contract: Raptor, F-22, Raptor, models/local/raptor.glb. Source mesh raw xyz to Godot (.0996*y, .043335-.0996*z, 4.02861-.0996*x), tire floor -2. Root RaptorBody (single paint), RaptorCanopy, RaptorFrame, RaptorDeck, RaptorClosed, Pilot, Helmet, standard gear roots. Optional additional details. No remote operations or changes to original. Local output ignored.
L3 T1: required model test failed before conversion, then passed after offline Blender export and Godot import, including parent rerun. Original three texture hashes retained. Fork and lamps moved together to ground the nose tire. Risk: none.
