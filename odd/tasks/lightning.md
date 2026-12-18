# F-35 Lightning II — feat/f35-lightning
Local aircraft integration using offline Blender and Godot headless and Vulkan checks.
Delivery: ask-on-risk, forecast ~550 authored lines. Parent owns commits. No publishing.
## Specs
S1 “now lets do another aircraft the F35 here /home/juancasanueva/Downloads/f-35_lightning_ii_-_fighter_jet_-_free.glb” — Verify this model in the hangar and in flight with existing fleet behavior. Assumption: clean configuration as supplied.
## Tasks
T1 S1 delegated, done: independent Blender conversion, source credit and geometry checks.
T2 S1 delegated, active: independent runtime registration, visuals and integration tests. Risk: item 3 (shared fleet, controls and effects).
T3 S1 inline, pending: seam check, guide and rendered inspection. Delegate full suite and independent item 3 verification.
## Log
L1 now lets do another aircraft the F35 here /home/juancasanueva/Downloads/f-35_lightning_ii_-_fighter_jet_-_free.glb
L2 Base 8e75813. Disjoint model and runtime units. Lightning, F-35, Lightning II, models/local/lightning.glb. Source mesh raw xyz to Godot (.1*y, .5651045-.1*z, 2.185935-.1*x), tires on -2. Separate LightningBody, LightningCanopy, LightningFrame, LightningDeck, LightningClosed, Pilot, Helmet and standard gear nodes. Preserve original; no local artwork in Git.
L3 T1: required model test RED for missing aircraft then caught an axle attached to a door. GREEN after correcting the split and reimporting, including parent rerun. Nose strut shortened by 82 mm to level the tires. Original GLB unchanged. Risk: none.
