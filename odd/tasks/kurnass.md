# F-4E Kurnass — feat/f4e-kurnass
Integrate the supplied Israeli Phantom, donor landing gear and selectable visual loadouts. Offline Blender and Godot 4.8 headless/Vulkan.
Delivery: ask-on-risk, forecast ~1000 authored lines plus bundled GLB. Local commits, no publishing.
## Specs
S1 "now lets do another aircraft. the F4E Kurnass from israel. the file is here  f-4e_kurnass_with_gbu-15.glb in the Download folder. for the loudout, the model comes with GBU-15 and also we will provide GBU-24 whic his here gbu-24_paveway_iii_lgb.glb. Does the model come with langing gear?" — Verify selection, flight, visual loadout and gear. Assume mutually exclusive pairs on the same pylons, original pair by default, Clean available.
S2 "I have this other model of an F4 f-4_phantom_ii_-_fighter_jet_-_free.glb you can get the landing gears from this model" — Verify the donor gear in the hangar and retracted in flight.
S3 "I have another model f-4e_kurnass_with_agm-62a_walleye_i.glb which has another weapon we can add and two extra pylons we can also add" — Verify the additional outer pylons, Walleye pairs and mixed loadout.
## Tasks
T1 S1/S2/S3 delegated, done (1a544a6): offline Blender conversion, source attribution, bundled model and geometry checks. Risk: none.
T2 S1/S3 delegated, done (1cf8257): selectable loadout, persistence and regression tests. Risk: item 3 (shared store selection).
T3 S1/S2/S3 delegated, done (1cf8257): fleet, crew, canopies, gear, flight animations and regression tests. Risk: item 3 (shared fleet and animation).
T4 S1/S2/S3 inline, done (1cf8257): seam check and rendered inspection, delegated regression suite and independent item 3 verification.
## Log
L1 now lets do another aircraft. the F4E Kurnass from israel. the file is here  f-4e_kurnass_with_gbu-15.glb in the Download folder. for the loudout, the model comes with GBU-15 and also we will provide GBU-24 whic his here gbu-24_paveway_iii_lgb.glb. Does the model come with langing gear?
L2 2026-12-18 I have this other model of an F4 f-4_phantom_ii_-_fighter_jet_-_free.glb you can get the landing gears from this model
L3 Base 8c0b59f. Kurnass supplied gear-up; donor has complete deployed gear. Three substantial disjoint parallel units, shared contract: Kurnass / F-4E / Kurnass; models/local/kurnass.glb. Raw to Godot (-x,z+.80,y), tires y=-2. Root KurnassBody, KurnassDeck, KurnassCanopy, KurnassFrame, KurnassRearCanopy, KurnassRearFrame, KurnassWindscreen, Pilot, Helmet, RearPilot, RearHelmet and standard nine gear meshes; KurnassGBU15 / KurnassGBU24 pair roots. Pylons fixed. Preserve original downloads.
L4 2026-12-18 I have another model f-4e_kurnass_with_agm-62a_walleye_i.glb which has another weapon we can add and two extra pylons we can also add
L5 KurnassOuterPylons fixed, KurnassWalleye inboard and KurnassOuterWalleye outboard. Inboard choices exclusive, outboard pair independent. Original GBU-15 pair default.
L6 T1 RED missing model, GREEN after offline Blender conversion, reimport and model checks. All four original hashes unchanged. 34 embedded images. Parent model rerun passed, 333 authored lines, medium under_budget.
L7 T2 RED missing kit + invalid masks, GREEN on synthetic then real hangar, fleet, loadout, Flagon and Barak. T3 RED missing registration and animation, GREEN on Kurnass lifecycle, previous YF-23 tests and fleet animation checks. Parent reran all three Kurnass tests, inspected 13 Vulkan views, changed the gear camera to show the strut clear of the mechanic, and reran Vulkan successfully.
L8 T4 independent S1–S3 verification passed, including missing model and fleet restoration. Incorporated the restore probe and reran it, Kurnass and selector. 120 headless scripts passed; showflight has a pre-existing exit leak warning. GPU benchmarks flyby and performance excluded. Selector, fleet and Flagon loadout baseline/candidate output and status matched. T2 (138 authored lines) and T3 (412 including resume test) form one playable unit: registration must not expose overlapping stores without the kit. Total 883 authored lines excluding generated files and log.
L9 Runtime unit 1cf8257 assessed high_risk (item 3: shared fleet and loadout helpers), review pending for combined slice from 8c0b59f.
L10 Review granted, approved and acknowledged for 8c0b59f..1cf8257. Both lenses flagged the same non-blocking coverage gap: tests/wing_panels.gd:73 checks spoiler geometry rather than motion at neutral and opposing rolls. No blocking findings. Local work complete.
