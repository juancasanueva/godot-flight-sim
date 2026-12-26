# F-35 Lightning II cockpit

New modelled cockpit for the F-35, aircraft id `Lightning`, with baked light and working displays, at the level of the other thirteen.
Branch `feat/lightning-cockpit` from main 963e0c3. Delivery `ask-on-risk`, forecast ~4500 authored lines plus models and light sheets. Tests: `python3 tests/run.py`, `tests/lightning_cockpit.gd`, `tests/lightning_light.gd`.

## Specs

- S1: "Lets do the F35 cockpit.": the pilot's seat of the F-35 gets its own modelled cockpit in place of the common dashboard, with a working panoramic touch display, helmet symbols, standby instrument, keys, lights and start-up switches, like the other modelled cockpits.
- S2: "I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost." The five attached pictures are the reference for the layout and the materials (L2, L3). "here we can see the circular frame": five later pictures are the reference for the shape of the canopy arch (L7).
- S3: "Make whatever change you need, 3d model, light, shadows, surfaces, etc."
- S4: "Have a look at the F35 D [five images] CS manual for references if available or any other references."
- S5 (standing): the other cockpits, cities and missions keep their behaviour; memory limit in place; all geometry and drawing original.

## Tasks

- [x] T1 (S4) References and measures of the pictures. Route: inline.
- [x] T2 (S2, S3) Models: front with quarter panels and pedestal, canopy bow and sills, sides, seat. Route: front and canopy inline, sides and seat delegated (L4). Commit 2c485f3.
- [x] T3 (S1) Station, systems, faces, display pages, helmet symbols; registered in `interior.gd`. Route: inline. Commit 628c255.
- [x] T4 (S2, S3) Baked light, tuning against the pictures, final bake. Route: inline. Commit 2c485f3.
- [x] T5 (S1, S5) Tests, and the tests that use the F-35 as sample of the common cockpit. Route: inline. Commit 628c255.
- [x] T6 (S5) Docs, frame time, whole suite, assessment. Route: inline. Commit be3408d.
- [x] T7 (S2) No flicker on the walls of the footwell (L16). Route: inline. Commit 9c56255.

## Log

- L1 (2026-12-26, original request): "Lets do the F35 cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost. Make whatever change you need, 3d model, light, shadows, surfaces, etc. Have a look at the F35 D [five images] CS manual for references if available or any other references."
- L2: The pictures: a grey and black cockpit from the left (1600x826), three views of a dark one with its display lit (2000x1125 twice, 1920x1080), and one in flight over a city (1200x675).
- L3 References: the five pictures; the public user guide of a simulator model of the aircraft ([F-35 user guide](https://orbx-user-guides.storage.googleapis.com/indiafoxtecho-f35-msfs-user-guide-687e47.pdf)) with numbered views of every panel and display page. There is no official DCS F-35 and no public manual of it.
- L4 Writer reason for the sides and the seat: parallel units with their own files, built while the front and the canopy are written inline.
- L5 Measures: the cameras of five pictures of the same cockpit were solved together (about 2 px, display glass 508 by 203 mm). In millimetres from the eye (right, down, forward): glass from 201 down, 664 forward to 399 down, 616 forward; hood edge 153 down, 621 forward; quarter frames out to 460, 383 down, 580 forward; console tops 656 down; stick head 451 down, 390 forward at 335 right; bow foot at 285 to 382 forward.
- L6 The aircraft has no head-up display glass and no mirrors. Its symbols come from the helmet: they stand ahead of the nose, and a shorter set follows the pilot's head when it looks away.
- L7 (2026-12-26, while the front was being modelled): "here we can see the circular frame", with a picture (U6) and four more without words (U7 to U10): the round arch from the pilot's eye, from the left and from behind. The arch was traced from them and stands whole in the default view, which looks 0.17 rad below the horizon.
- L8 The sides and the seat came from two helpers with their own files, and were joined in the parent's tree. The lid of the side consoles pierced the quarter panels as dark blades, so it was cut back.
- L9 The glass of the display first stood behind a plate of its unit and was dark: it is now the foremost part. The hood at its right cheek has the amber lens for every caution, which a station needs.
- L10 The display is one touch glass of 2240 by 896 pixels: a strip, four windows and eight small ones with 15 pages, drawn one large and one small window per frame. The names of the pages follow the public guide of L3, the drawing is original.
- L11 After a look at a dogfight: one red border around the whole glass instead of one per window, and thicker, deeper green symbols in the helmet.
- L12 `trim_kit.gd` and `dashboard.gd` lose only the rows of the F-35: both look a jet up by its name, so the Flagon, Felon, Widow and Mirage stay the same: every mesh, place and color of their dashboards equals that of the code before.
- L13 Final light: 40 samples on sheets of 2048 pixels, one part per process. `lightning_cockpit` and `lightning_light` pass with it. Median frame time at 1920x1080: Lightning 16.5 ms, Gripen 17.2 ms, Eagle 18.0 ms.
- L14 Whole suite: 284 of 284 tests passed in 12 min 51 s, with the final light and the code of the commits below.
- L15 Assessment of 963e0c3..be3408d: medium, `under_budget`, no review due. Risk: none, because the only change to shared code drops rows that only the F-35 used (L12). Next: push and merge when the user asks.
- L16 (2026-12-26, after flying it): "There is a texture flicker over there (to a black texture)", with a screenshot of the left wall of the footwell.
- L17 Cause: the ribbed sheet of the footwell and the inner face of the console lay in one plane for 45 mm, and the hidden one has almost no light on it. The console now ends 1.6 mm behind the sheet. A comparison of all large faces of the four parts found the same on the right side, on the rear wall, on the lid under the display and at two hose clamps: all parted, sides and seat baked again. `check_planes()` in `lightning_cockpit` fails on the old model at that very place.
- L18 Checks after the fix: pictures of both walls from five places without a black patch, where the old model showed one; `lightning_cockpit` and `lightning_light` pass. The whole suite ran before this fix (L14), and only models and one test of the F-35 changed since. Risk: none.
