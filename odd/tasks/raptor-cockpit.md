# F-22A (Raptor) cockpit

New modelled cockpit for the F-22A, aircraft id `Raptor`, with baked light and working displays, at the level of the other nine.
Branch `feat/raptor-cockpit` from main 505e279. Delivery `ask-on-risk`, forecast ~4000 authored lines plus models and light sheets. Tests: `python3 tests/run.py`, `tests/raptor_cockpit.gd`, `tests/raptor_light.gd`.

## Specs

- S1: "Lets do the F22 cockpit.": the pilot's seat of the F-22 gets its own modelled cockpit in place of the common dashboard, with six working displays, keypad, head-up display, lights and start-up switches, like the other modelled cockpits.
- S2: "I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost." The two attached pictures are the reference for the layout and the default view: head-up display in a black arch, keypad below it, two small displays beside the keypad, three large displays below, one more on the pedestal, black rails with a row of round holes, sidestick at the right, throttles at the left, no canopy frame and no mirrors.
- S3: "Make whatever change you need, 3d model, light, shadows, surfaces, etc."
- S4: "Have a look at the F22 DCS manual for references if available or any other references."
- S5 (standing): the other cockpits, cities and missions keep their behaviour; memory limit in place; all geometry and drawing original.

## Tasks

- [x] T1 (S4) References and measures of the pictures. Route: inline.
- [x] T2 (S2, S3) Models: front, canopy rails, sides, seat. Route: front and canopy inline, sides and seat delegated (L4).
- [x] T3 (S1) Station, systems, faces, display pages; registered in `interior.gd`. Route: inline.
- [x] T4 (S2, S3) Baked light, tuning against the pictures, final bake. Route: inline. Commit: 64148f1.
- [x] T5 (S1, S5) Tests, and the tests that use the F-22 as sample of the common cockpit. Route: inline. Commit: 28b5aa6.
- [x] T6 (S5) Docs, frame time, whole suite, assessment. Route: inline. Commit: d5528cc, 4068d35.

## Log

- L1 (2026-12-24, original request): "Lets do the F22 cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost. Make whatever change you need, 3d model, light, shadows, surfaces, etc. Have a look at the F22 DCS manual for references if available or any other references." Two pictures followed without text: the cockpit of a DCS F-22A (640x360, straight ahead) and that of a Flight Simulator F-22A (1920x1031, head-up display, keypad, displays, right rail and sidestick).
- L2: No DCS manual of the F-22 has pictures of the panels: the manual of the free mod covers installation and keys. Used instead: a photograph of the real cockpit in a museum (Wikimedia Commons), the public manual of the Flight Simulator model for the names of the consoles, and published sizes: main display 8 x 8 in, three of 6.25 in, two of 3 x 4 in.
- L3: The pictures disagree with the photograph on some materials. The layout follows the pictures; the materials follow the photograph: black cases with a pale line around the glass, white keys, black shield with a worn blue edge, red warning lights, yellow handles beside the seat.
- L4: Writer reason for the sides and the seat: parallel units with their own files, built while the front and the canopy rails were written inline.
- L5 (2026-12-24): The worn blue edge of the shield (L3) looked like a painted blue frame in the game and neither attached picture has it, so the edge is black. Scraps of black tape on the leg walls read as damage and were removed.
- L6: Hole maps from three head positions found one real gap: a slit of about 1 mm between the top of the right wall and the backing of its round holes. RED `check_ledge` in `tests/raptor_cockpit.gd` against the old model, GREEN after `raptor_sides.py` widened the cap of the wall.
- L7: Shared change (`interior.gd`, `dashboard.gd`, `trim_kit.gd`): a signature of names, bounds, transforms, vertex counts, mirrors and dials of all 18 aircraft is the same before and after, except for the F-22.
- L8: Tests that used the F-22 as a sample of the common digital cockpit (`aircraft_live`, `cockpit_kit`, `raptor`) now expect its own.
- L9: Final bake of the four parts in place. Frame time at 1080p: F-22 13.8 to 13.9 ms, F-4E 13.9 ms, F-15E 15.3 ms.
- L10: Commits 64148f1 (models and light), 4dc95b6 (displays and lights), 28b5aa6 (station and tests), 9b96dd9 (common dashboard), d5528cc (docs). Native assessment of 505e279..04f9fe3: medium, `under_budget`, no review due.
- L11: Whole suite at 04f9fe3: 272 of 272 tests passed in 13 min 48 s within 7 GB.
- L12: Independent verifier (risk item 3): S1 and S5 pass; the other 17 aircraft are the same as at 505e279, and nothing is left behind when the player switches aircraft. Its small findings are fixed in 4068d35: scale of the camera picture (RED in `tests/raptor_cockpit.gd`), sixth message over the steering line, two sentences of the README. Left as they are, because other aircraft share the code: a page key pressed while a missile borrows the display restores the page before it; the camera page of the F-4E draws its box at .7 of the picture.
- L13: The attitude page of the F-15E got an optional scale for the F-22. Old and new code draw the same pixels at the default scale in four attitudes. Eight tests of both aircraft passed after the change.
