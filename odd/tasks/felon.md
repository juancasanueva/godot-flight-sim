# Su-57 Felon — feat/su57-felon
Local aircraft integration using offline Blender and Godot headless and Vulkan checks.
Delivery: ask-on-risk, forecast ~550 authored lines. Parent owns commits. No publishing.
## Specs
S1 “lets do another aircraft the Su57 here /home/juancasanueva/Downloads/sukhoi_su-57_felon_-_fighter_jet_-_free.glb” — Verify this model in the hangar and in flight with existing fleet behavior. Assumption: clean configuration as supplied.
## Tasks
T1 S1 delegated, done 00391a3: independent Blender conversion, source credit and geometry checks.
T2 S1 delegated, done 22a6981: independent runtime registration, visuals and integration tests. Risk: item 3 (shared fleet, controls and effects).
T3 S1 inline, done 22a6981: seam check, guide and rendered inspection. Delegated full suite and independent item 3 verification.
## Log
L1 lets do another aircraft the Su57 here /home/juancasanueva/Downloads/sukhoi_su-57_felon_-_fighter_jet_-_free.glb
L2 Base 0091303. Parallel disjoint model and runtime units. Felon, Su-57, models/local/felon.glb. Source mesh raw xyz to Godot (.1*y, .420507-.1*z, 1.0989-.1*x), tires on -2. Separate FelonBody, FelonCanopy, FelonFrame, FelonDeck, FelonClosed, Pilot, Helmet and standard gear nodes. Preserve original; no local artwork in Git.
L3 T1: required model test RED before import, GREEN after offline Blender export and Godot import, including parent rerun. Grounded front wheels by extending the strut; fixed windscreen, moving frame and separate port fin lens. Original GLB unchanged and all three source texture hashes retained. Risk: none.
L4 T1: 290 authored lines, medium under_budget. T2: registration and cockpit tests RED then GREEN. Required Felon, aircraft_live, mechanics, canopies, raptor and wing_panels passed. T3: parent Vulkan run passed; inspected eight captures including gear, canopy, cockpit and flight. Selector stdout, stderr and exit match the baseline.
L5 All 102 headless scripts passed; two GPU benchmarks excluded per README. Existing showflight shutdown warning. Independent verifier passed S1 and the F-22 baseline comparison. Integrated the braking, preview isolation and aircraft switch probe into tests/felon.gd; full fleet, minimal fleet and missing Felon all passed the expanded check.
L6 22a6981: 567 net authored changed lines through T3. Review triggered by item 3, consent granted. Readability and reliability approved the two-commit range; acknowledgement consumed review authority. Non-blocking follow-ups: validate all cockpit parts before replacing an installation and verify F-22 order even without an A-10.
L7 S1 complete locally. Converted model and textures remain outside Git. No publication requested.
