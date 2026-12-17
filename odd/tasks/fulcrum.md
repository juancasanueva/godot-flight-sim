# MiG-29 Fulcrum — local aircraft with selectable Russian stores
Branch feat/mig-29 · base 21bb830 · ask-on-risk (~550 authored lines) · Blender offline, Godot headless and Vulkan.
## Specs
S1 “Lets add another aircraft, the MIG-29 here /home/juancasanueva/Downloads/mig-29_-_fighter_jet_-_free.glb.” Verify supplied model in hangar and flight alongside fleet.
S2 “For the loudout, use the same russian weapons we have in the Su-35 using the pylons of the Mig29 model” Verify eight cosmetic choices on original pylons, independent saved selection, Clean and flight.
## Tasks
- T1 S1/S2 Blender conversion and geometry tests · delegated · done · 16a24e2.
- T2 S2 Loadout, mounting and persistence tests · delegated · d58b9ff, approved.
- T3 S1/S2 Aircraft registration, mechanics, selector and integration tests · delegated · done · 6c72fd9.
## Log
L1 Lets add another aircraft, the MIG-29 here /home/juancasanueva/Downloads/mig-29_-_fighter_jet_-_free.glb. For the loudout, use the same russian weapons we have in the Su-35 using the pylons of the Mig29 model
L2 Parallel disjoint work units using a fixed scene contract; parent owns git, integrated verification and imports. Assumption: three native pairs, outer R-73/R-77M, middle R-77/RVV-AE-PD, inner R-27R/R-33/Kh-29/LASM. Fulcrum, MiG-29, models/local/fulcrum.glb; roots Fulcrum{Body,Rails,Canopy,Deck,Hud,Closed,Lenses,Lamps}, Pilot, Helmet, {Nose,Port,Starboard}{Gear,Wheel,Door}. Nose -Z, floor -2. T2/T3 risk item 3: shared station and fleet behavior.
L3 T1: 243 lines; medium under_budget. Blender conversion and Godot tests/fulcrum_model.gd RED absent then GREEN. Unused UV layers broke Godot panel splitting in Vulkan; retained only UV0 (all three maps), verified RED to GREEN. Lamps parented to nose strut and main doors instead of static root.
L4 T2: 228 lines, cumulative 471, high risk item 3 review due. Fulcrum loadout RED then GREEN; all 16 mesh contacts verified, all 16 failed with 35 cm offset in scratch negative control. Independent verifier confirmed Flanker saves and behavior match 21bb830.
L5 T3: Registration RED then GREEN. Godot 4.8 Vulkan hangar, gear, canopy, loadout and flight captured with original rails; all 23 headless scripts passed. Independent S1/S2 probes passed, including swapping, Clean and flight.
L6 T1/T2: 21bb830..d58b9ff review granted, approved and acknowledged. Two informational findings (loadout layout reuse and optional artwork test fixture); no blockers.
L7 T3: 251 lines, cumulative 722 before closing notes. High risk item 3 review d58b9ff..6c72fd9 granted, approved and acknowledged. Non-blocking test suggestions: assert the absent Hornet has no slot and check Clean immediately in the hangar integration test. No publishing requested.
