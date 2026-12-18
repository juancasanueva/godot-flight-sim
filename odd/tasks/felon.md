# Su-57 Felon — feat/su57-felon
Local aircraft integration using offline Blender and Godot headless and Vulkan checks.
Delivery: ask-on-risk, forecast ~550 authored lines. Parent owns commits. No publishing.
## Specs
S1 “lets do another aircraft the Su57 here /home/juancasanueva/Downloads/sukhoi_su-57_felon_-_fighter_jet_-_free.glb” — Verify this model in the hangar and in flight with existing fleet behavior. Assumption: clean configuration as supplied.
## Tasks
T1 S1 delegated, done: independent Blender conversion, source credit and geometry checks.
T2 S1 delegated, active: independent runtime registration, visuals and integration tests. Risk: item 3 (shared fleet, controls and effects).
T3 S1 inline, pending: seam check, guide and rendered inspection. Delegate full suite and independent item 3 verification.
## Log
L1 lets do another aircraft the Su57 here /home/juancasanueva/Downloads/sukhoi_su-57_felon_-_fighter_jet_-_free.glb
L2 Base 0091303. Parallel disjoint model and runtime units. Felon, Su-57, models/local/felon.glb. Source mesh raw xyz to Godot (.1*y, .420507-.1*z, 1.0989-.1*x), tires on -2. Separate FelonBody, FelonCanopy, FelonFrame, FelonDeck, FelonClosed, Pilot, Helmet and standard gear nodes. Preserve original; no local artwork in Git.
L3 T1: required model test RED before import, GREEN after offline Blender export and Godot import, including parent rerun. Grounded front wheels by extending the strut; fixed windscreen, moving frame and separate port fin lens. Original GLB unchanged and all three source texture hashes retained. Risk: none.
