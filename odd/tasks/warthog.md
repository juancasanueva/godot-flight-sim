# A-10 Thunderbolt II — optional local aircraft
Branch feat/a-10 from dc33e4d · ask-on-risk (~760 authored lines) · Blender offline, Godot headless and Vulkan.
## Specs
S1 “lets do another aircraft: A-10 Thunderbolt II here /home/juancasanueva/Downloads/a-10_thunderbolt_ii_-_free.glb.” Verify selectable aircraft in hangar and in flight with existing fleet.
S2 “For the weapons, use a sidewinder, MAverivk and GBUs” Verify all three visual loadout choices, independently and together in hangar and flight.
S3 “make the aircraft selector be in two lines” Verify centered, non-overlapping rows, clickable tabs and keyboard order.
## Tasks
T1 S1 delegated, done 27df0e0 (missing model RED → GREEN): offline converter and native model tests. Independent model surface.
T2 S2 delegated, done b334d1e (loadout RED → GREEN): US pack mounts and hangar toggles with profile tests. Independent loadout surface.
T3 S1–S2 delegated, done 01b2103 (registry RED → GREEN): fleet, hangar, flight effects and integration checks. Independent runtime surface.
T4 S1–S3 inline, done: seam check, Vulkan inspection, guide and integration checks in 01b2103 and 67da451; delegated suite and item 3 verification passed.
T5 S3 inline, done 67da451 (one row RED → two rows GREEN): two-row selector and regression checks. Shared header hit testing, risk item 3.
## Log
L1 lets do another aircraft: A-10 Thunderbolt II here /home/juancasanueva/Downloads/a-10_thunderbolt_ii_-_free.glb. For the weapons, use a sidewinder, MAverivk and GBUs
L2 Parallel implementation on disjoint surfaces, each with tests/docs. Contract: Warthog, A-10, Thunderbolt II, models/local/warthog.glb, WarthogBody/Canopy/Frame/Deck/Closed, Pilot, Helmet, standard gear roots. Godot raw (s*y, .18415068935-s*z, .8149452696-s*x), s=.0994815339181, tire floor -2. Assumption: paired AIM-9X, AGM-65, GBU-24 via Q/W/E and 0 Clean; full default 7; separate US pack optional. T2 exposes flight/airframe/warthog_stores.gd static fit(jet) and KIT.parts; T3 calls it in Aircraft.create and uses KIT.parts for suspension. Risk item 3 shared fleet and selector. Parent owns git and integration.
L3 Missing registration, model, stores and control surfaces failed tests first. Offline Blender conversion preserved three texture hashes. Godot model, loadout, control and integration checks passed. Vulkan at 1280 and 1600 verified hangar, gear, canopy, engines, clean and loaded views and flight. Tests use temporary profiles, not the player's settings.
L4 Full suite 95/97 on first run; Barak and MiG-29 assumed a single row alongside the header. After correcting that assumption all five affected tests passed. Independent S1–S2 verifier: all eight masks, with/without pack launch, invalid mask and Flagon baseline passed. No blockers.
L5 2026-12-17: make the aircraft selector be in two lines
L6 S3 RED with one row, GREEN with two. Verified in Vulkan at 800, 1280 and 1600 px. Independent baseline failed, candidate passed for 2–10 aircraft at nine widths. Added regression checks for gap/edge clicks, wraparound and the compact threshold; selector rerun passed. Full updated suite passed 98/98; only existing showflight ObjectDB shutdown warning. GPU benchmarks excluded. S1–S2 roundtrip probe integrated; invalid saved mask preserves Barak Clean.
L7 27df0e0: 299 lines including tracker and UID, medium under_budget. T2 shared selection and native loadout defaults: risk item 3.
L8 b334d1e: 143 more lines including tracker and UIDs; first assessed slice 438 lines, high via item 3. Consent granted, approved and acknowledged, authority burned. Non-blocking follow-up: guard missing store nodes in the loadout test. T5 shared selector drawing and hit testing: risk item 3.
L9 67da451: 110 more lines including tracker and UID. High via item 3, consent granted, approved and acknowledged, authority burned. Non-blocking follow-up: retain the compact-width click probe in the suite (independent probe passed at 929 px). T3 shared aircraft registry, hinge handling and engine effects: risk item 3.
L10 01b2103: 365 more lines including tracker and UID. High via item 3, consent granted, approved and acknowledged, authority burned. Non-blocking follow-ups for tests/warthog.gd: explicitly assert store nodes exist and retain W/E interaction coverage in addition to mouse inputs. Independent keyboard and rendered checks passed.
L11 S1–S3 complete locally; 900 authored lines through 01b2103 (net diff excluding generated UIDs). No publication requested. Original and converted models remain local.
