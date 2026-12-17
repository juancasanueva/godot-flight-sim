# MiG-29 Fulcrum — local aircraft with selectable Russian stores
Branch feat/mig-29 · base 21bb830 · ask-on-risk (~550 authored lines) · Blender offline, Godot headless and Vulkan.
## Specs
S1 “Lets add another aircraft, the MIG-29 here /home/juancasanueva/Downloads/mig-29_-_fighter_jet_-_free.glb.” Verify supplied model in hangar and flight alongside fleet.
S2 “For the loudout, use the same russian weapons we have in the Su-35 using the pylons of the Mig29 model” Verify eight cosmetic choices on original pylons, independent saved selection, Clean and flight.
## Tasks
- T1 S1/S2 Blender conversion and geometry tests · delegated · done · 16a24e2.
- T2 S2 Loadout, mounting and persistence tests · delegated · in progress.
- T3 S1/S2 Aircraft registration, mechanics, selector and integration tests · delegated · in progress.
## Log
L1 Lets add another aircraft, the MIG-29 here /home/juancasanueva/Downloads/mig-29_-_fighter_jet_-_free.glb. For the loudout, use the same russian weapons we have in the Su-35 using the pylons of the Mig29 model
L2 Parallel disjoint work units using a fixed scene contract; parent owns git, integrated verification and imports. Assumption: three native pairs, outer R-73/R-77M, middle R-77/RVV-AE-PD, inner R-27R/R-33/Kh-29/LASM. Fulcrum, MiG-29, models/local/fulcrum.glb; roots Fulcrum{Body,Rails,Canopy,Deck,Hud,Closed,Lenses,Lamps}, Pilot, Helmet, {Nose,Port,Starboard}{Gear,Wheel,Door}. Nose -Z, floor -2. T2/T3 risk item 3: shared station and fleet behavior.
L3 T1: 243 lines; medium under_budget. Blender conversion and Godot tests/fulcrum_model.gd RED absent then GREEN. Unused UV layers broke Godot panel splitting in Vulkan; retained only UV0 (all three maps), verified RED to GREEN. Lamps parented to nose strut and main doors instead of static root.
