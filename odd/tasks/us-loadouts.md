# US aircraft hangar artwork
Branch feat/us-loadouts from 1f47d2e · ask-on-risk publication · forecast ~650 authored lines. No publication requested.
Godot 4.8 headless scripts with isolated profiles, Vulkan captures and local GLB geometry comparisons.

## Specs
S1 “I have 3d models for US weapons here: /home/juancasanueva/Downloads/us_weapon_pack.glb. Use then for the american aircraft.” Verify the local pack in hangar, clean and equipped views, and flight.
S2 “Note that some airctaft already have some weapons /f15 F15E) so you should mix them? or use the more detailed ones?” Compare native and supplied art; keep better detail, avoid overlaps and check existing optional equipment.
Assumptions: cosmetic only, same hangar controls and persistence conventions as the Su-35. Respect local-only art and existing exports.

## Tasks
T1 S1 · inline · complete 9efb525 · inspect/import pack and share its mesh loader
T2 S1 · delegated · complete c50d451 · independent clean-jet mounting and Hornet fold
T3 S1–S2 · delegated · complete 98cd347 · independent integration with native F-14 and F-15E art
T4 S1–S2 · inline · complete (this commit, feat(hangar): select and restore US aircraft loadouts) · selection, saves, legacy fallback and flight integration
## Log
L1 I have 3d models for US weapons here: /home/juancasanueva/Downloads/us_weapon_pack.glb. Use then for the american aircraft. Note that some airctaft already have some weapons /f15 F15E) so you should mix them? or use the more detailed ones?
L2 Local geometry comparison: the installed F-15EX is clean. The F-15E wing missiles are 462–504 triangles each vs 1,425–1,606 in pack; leave tank, bomb and pod groups alone. Retain the F-14's more detailed Phoenix and short rail stores, add AIM-7 as an alternative. Exclude the oversized GBU-57. Parallel writers for separate groups of aircraft with disjoint visuals and tests; parent owns shared kit wiring. Risk: item 3 (shared hangar choices and saves).
L3 T1 RED missing loader, GREEN tests/us_pack.gd with required local art. Byte-identical ignored GLB. 99 lines; medium under_budget. Risk: none.
L4 T4 independent controls probe RED: Falcon should have a loadout. Fit groups in Trim before rest heights are recorded so ground compression moves stores too.
L5 T2 and T3 RED missing scripts then GREEN tests/us_wings.gd and tests/us_native.gd, repeated by parent. Covered local and bundled Falcon, Hornet fold/flex and both native kits. Both medium under_budget, 418 cumulative lines including UIDs. Risk: none on standalone helpers.
L6 T4 GREEN BAY_REQUIRE_US=1 tests/us_loadout.gd headless and Vulkan at 1600x900; inspected all five equipped previews and folded Hornet. Related suite 15/15 passed. Independent verification next.
L7 Independent probes: S2 met, original F-15E wing group 1,932 vs new 6,062 triangles. Native fallback including save bytes and exit matched baseline without the pack. S1 direct Space launch after restart failed: the saved F-16 selection applied only on leaving the hangar. Reproduced on lead and wingmen. Apply the fleet on startup, share the live selection with escorts. Extended tests/us_loadout.gd RED → GREEN including invalid masks, fleet and wingmen passed, independent restart recheck passed for mask 21. Risk: item 3 (shared hangar and fleet behavior); assess the open slice at commit. No remote delivery requested.
