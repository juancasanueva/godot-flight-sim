# Dassault Mirage 2000 · feat/mirage
Bundle and fly the supplied model unarmed. Godot 4.8 headless checks and rendered inspection.
Base fe6792a. Delivery: ask-on-risk, ~530 authored lines estimated, local work units only.
## Specs
S1 "lets do another aircfaft dassault_mirage_2000_-_fighter_jet_-_free.glb." — use the supplied GLB, verify selection, hangar, gear, controls, cockpit and flight.
S2 "This model has pylons but does not have weapons. Do not add any weapons yet. We will do that later." — retain the original rails, no stores or loadout. Interpret unarmed as also keeping the separate practice guns and missiles safe for this jet.
## Tasks
T1 S1–S2 delegated, done 36398e7: Blender import, rig, attribution and model tests. Independent asset work parallel with T2. Risk: none.
T2 S2 delegated, in progress: keep Mirage unarmed in the simulator, including practice mode. Independent gunnery behavior parallel with T1. Risk: item 3 shared weapon modes.
T3 S1–S2 inline, pending: register, fit and fly the rig with empty pylons, document and test integration. Risk: item 3 shared aircraft selection.
T4 S1–S2 delegated, pending: independent verification and regression checks for shared behavior.
## Log
L1 lets do another aircfaft dassault_mirage_2000_-_fighter_jet_-_free.glb. This model has pylons but does not have weapons. Do not add any weapons yet. We will do that later.
L2 Source by bohmerang, CC BY-NC-SA 4.0, includes separate deployed and retracted gear assemblies and rails. Runtime key Mirage.
L3 T1 RED missing model → GREEN isolated Blender conversion, Godot import and mirage_model; parent main import and model check passed. 306 authored lines, medium under_budget.
