# Su-57 cockpit

New modelled cockpit for the Su-57, aircraft id `Felon`, with baked light and working displays, at the level of the other fourteen.
Branch `feat/felon-cockpit` from main 014cd43. Delivery `ask-on-risk`, forecast ~4500 authored lines plus models and light sheets. Tests: `python3 tests/run.py`, `tests/felon_cockpit.gd`, `tests/felon_light.gd`.

## Specs

- S1: "Lets do the Su-57 cockpit": the pilot's seat of the Su-57 gets its own modelled cockpit in place of the common dashboard, with working displays, head-up display, keys, lamps, lights and start-up switches, like the other modelled cockpits.
- S2: "very realistic like the F35": the detail, the materials and the baked light of the F-35 cockpit (`Lightning`), without its defects: no sheets that flicker, no gaps.
- S3: "[Image: sukhoi-su-57-stealth-jet-fighter-pixel-camouflage-18-4146337721.jpg]": the attached picture is the reference for the layout and the colours (L2).
- S4: "look for references".
- S5 (standing): the other cockpits, cities and missions keep their behaviour; memory limit in place; all geometry and drawing original.

## Tasks

- [x] T1 (S4) References and measures of the pictures. Route: inline.
- [x] T2 (S2, S3) Models: front with head-up display, quarter panels and pedestal, canopy bow and sills, sides, seat. Route: front and canopy inline, sides and seat delegated (L4). Commit 5b72377.
- [x] T3 (S1) Station, systems, faces, display pages; registered in `interior.gd`. Route: inline. Commit 2b17161.
- [x] T4 (S2, S3) Baked light, tuning against the pictures, overlap check, final bake. Route: inline. Commits 5b72377, c2c354e.
- [x] T5 (S1, S5) Tests, and the tests that use the Su-57 as sample of the common cockpit. Route: inline. Commit 2b17161.
- [x] T6 (S5) Docs, frame time, whole suite, assessment. Route: inline. Commit f4e3fea.

## Log

- L1 (2026-12-26, original request): "Lets do the Su-57 cockpit, very realistic like the F35 [Image: sukhoi-su-57-stealth-jet-fighter-pixel-camouflage-18-4146337721.jpg]  look for references"
- L2: The picture (1920x1080, a render): teal enamel, one panoramic display across the panel with radar, engine, fuel and flight windows, a second display with green keys above it, ears with keys and switches beside it, toggles with brass levers on the quarter panels, a small display on the right console, a dark polished centre stick.
- L3 References: photos of the cockpit of the export Su-57E shown in Dubai in November 2025 ([www1.ru](https://www1.ru/en/news/2025/11/19/redkie-kadry-kabinu-istrebitelia-su-57-vpervye-pokazali-iznutri.html)) and at an earlier show with its displays lit, and photos of the two-seater's display ([defencesecurityasia.com](https://defencesecurityasia.com/en/su-57d-panoramic-cockpit-okhotnik-drone-control/)). They show the same layout as the user's picture: one panoramic display with keys around it, a display with knobs above it, a small one on the right console, a wide head-up display, twin red handles. There is no DCS Su-57 and no public manual.
- L4 Writer reason for the sides and the seat: parallel units with their own files, built while the front and the canopy are written inline.
- L5 Measures: the camera of the user's picture was solved from the glass of its panoramic display (lens 2443 px, glass 2.73 times as wide as high). With a glass of 556 by 204 mm, in millimetres from its middle (right, down): upper display ±92, from -276 to -138, about 100 nearer than the glass; ears out to 272, -183 and 290, -126, about 60 nearer; quarter panels out to 400, 0; pedestal from 107 down.
- L6 Displays: the frame of a `Screen` part leans with its plane now, or the live window covers only part of the glass; `check_glasses` in `tests/felon_cockpit.gd` watches it.
- L7 Bake: the four parts at 40 samples and 2048 pixels, one after the other, 31 minutes, 3.7 GB at most. Nothing was packed again after it; the paint of the stick changed later and the geometry stayed the same to the byte.
- L8 Found in the last pictures and fixed: the stick looked black where the picture has polished metal; at nine in the morning the sun hid the upper display, so both displays of the panel have a coat (`mirrored_sun` in `crafted_dial.gdshader`, 4 percent for every other window as before); CRITICAL burned on the runway because the jet is low there, now only with the wheels up (RED: "Low with the wheels down is a landing, not an alarm").
- L9 Checks: `felon_cockpit`, `felon_light`, `felon`, `cockpit_kit`, `aircraft_live`, `fulcrum_light`, `flanker_cockpit`, `eagle_cockpit`, `lightning_cockpit` and `lightning_light` pass. The common dashboard of Flagon, Widow, Mirage and Strike is the same as before, vertex by vertex. Frame time at 1920x1080: Su-57 17.5 ms, F-35 16.8 ms, Su-35 17.4 ms. Overlap search: 194 places, all turned away from the pilot or of one paint on both sheets.
- L10 Whole suite on the committed tree: 286 of 286 tests passed in 13 min 19 s. Assessment of 014cd43..f4e3fea: medium, review not due (`under_budget`). Risk: none; the shared shader keeps its old value for every other window, and the removed dashboard row had only the Su-57 as user.
