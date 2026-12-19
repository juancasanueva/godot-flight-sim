# Saab JAS 39 Gripen · feat/gripen
Fly the supplied model with individual Western stores in the hangar. Godot 4.8 headless tests and Vulkan captures.
Delivery: ask-on-risk; ~1100 authored lines forecast, local work units only. Base 266e4cb.
## Specs
S1 "lest fo another aircraft the SAAB gripen which is in Downloads folder  saab_jas_39_gripen_-_fighter_jet_-_free.glb" — integrate supplied jet into selection, hangar and flight; verify model, gear, crew, controls and aircraft lifecycle.
S2 "for its weapons, use the air to air missiles we have on the other western aircrafts, and the GBUs, harms, etc... investigate in whych pulons we can put which weapons and allow all the possible weapons" — verify selectable store combinations and restrictions against existing artwork and referenced layout.
## Tasks
T1 S1 delegated, active: rig and bundle GLB with importer, attribution and model tests. Independent Blender unit; Risk: none.
T2 S2 delegated, active: independent Gripen station model and selection UI, persistence, docs and tests. Parallel with T1 on disjoint surfaces, fixture-based. Risk: item 3 shared loadout.
T3 S1–S2 inline, pending: register jet, presentation, flight and hangar integration; player guide and live checks. Risk: item 3 shared fleet.
T4 S1–S2 delegated, pending: independent verification of shared paths and regressions, parent inspects renders.
## Log
L1 lest fo another aircraft the SAAB gripen which is in Downloads folder  saab_jas_39_gripen_-_fighter_jet_-_free.glb    for its weapons, use the air to air missiles we have on the other western aircrafts, and the GBUs, harms, etc... investigate in whych pulons we can put which weapons and allow all the possible weapons
L2 Use C-series as layout reference, not a proven model designation. https://www.saab.com/products/gripen-c-series and https://milavia.net/aircraft/gripen/gripen_armament.htm. Game hangar only; existing practice modes unchanged. Wingtip Sidewinders; both wing stations Sidewinders, AMRAAM, Maverick, GBU-12 and both JDAMs; inner and center add GBU-24 export option. Center takes bombs, intake a targeting pod. Include AGM-88 on inner as clearly marked game-only choice, not a certification claim. Reuse models for family equivalents. Individual stations, empty allowed. No AIM-7 or proposed twin center AMRAAM. Model has fixed pylon geometry. Blender coordinates to Godot (-.1*y, .1*z+.01322, 3.112-.1*x).
