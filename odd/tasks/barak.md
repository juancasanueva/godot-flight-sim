# F-16C Barak II — separate local aircraft with donor artwork
Branch: feat/barak-ii · ask-on-risk (forecast ~530 authored changes) · Blender offline, Godot headless and Vulkan.
Base 4d7b887. Local work only. Independent units share a fixed scene contract.

## Specs
S1 “lets add another aircraft: the F16C Barack II here /home/juancasanueva/Downloads/f-16c_barak_ii.glb.” Check selectable hangar and flight alongside Falcon; use the asset's spelling Barak II.
S2 “Use the weapons provided by this model for the loadout” Check independent visual toggles, Clean and saved selection. Assume the supplied full configuration on first use.

## Tasks
- T1 S1/S2 Blender conversion and asset checks · delegated, done · 09cb393.
- T2 S2 Loadout, restoration and tests · delegated, done · 3e8b166.
- T3 S1/S2 Airframe, effects, selector, integration checks · delegated, done · a9f1b3e.

## Log
L1 lets add another aircraft: the F16C Barack II here /home/juancasanueva/Downloads/f-16c_barak_ii.glb.   Use the weapons provided by this model for the loadout
L2 Parallel independent exporter, loadout fixture and aircraft runtime with disjoint paths. Parent owns integrated checks and git. Optional models/local/barak.glb; root meshes BarakBody, BarakCanopy, BarakDeck, local Pilot/Helmet, three sets of Gear/Wheel/Door, BarakTip (AIM-9), BarakOuter (AIM-120), BarakTanks, BarakCenter. No other weapons pack. Existing F-16 gear substitutes for missing deployed gear.
L3 T1: Blender offline; model test RED absent then GREEN in isolation and in the project. 169 lines, medium under_budget.
L4 T2: Loadout RED then GREEN; custom choice carried into Vulkan flight. 104 lines, cumulative 273, medium under_budget. T3 Risk: item 3 (selector and wing-panel paths shared with the fleet).
L5 T3: Registry RED then GREEN. Parent imported in Godot 4.8 and captured Vulkan hangar, canopy, loadout and flight views. Adjusted wraparound and canopy checks after observing old last-slot and missing pane expectations. All 19 related headless suites passed; independent S1/S2 checks passed against 4d7b887, including unchanged geometry on prior aircraft. Added mouse-selection regression, reran installed Barak test successfully.
L6 T3: 195 lines, cumulative 468. High-risk review granted, approved and acknowledged for 4d7b887..a9f1b3e. Non-blocking test follow-ups: avoid assuming the last slot, restore Clean into a fresh fleet and cover the narrow selector row.
