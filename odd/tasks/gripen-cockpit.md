# Saab Gripen cockpit

New modelled cockpit for the Gripen, aircraft id `Gripen`, with baked light and working displays, at the level of the other twelve.
Branch `feat/gripen-cockpit` from main 5e1df2a. Delivery `ask-on-risk`, forecast ~4000 authored lines plus models and light sheets. Tests: `python3 tests/run.py`, `tests/gripen_cockpit.gd`, `tests/gripen_light.gd`.

## Specs

- S1: "Lets do the Saab Grippen cockpit.": the pilot's seat of the Gripen gets its own modelled cockpit in place of the common dashboard, with working displays, keys, head-up display, warning captions, lights and start-up switches, like the other modelled cockpits.
- S2: "I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost." The two attached pictures are the reference for the layout and the materials (L2, L3).
- S3: "Make whatever change you need, 3d model, light, shadows, surfaces, etc."
- S4: "Have a look at the Grippen [two images] DCS manual for references if available or any other references."
- S5 (standing): the other cockpits, cities and missions keep their behaviour; memory limit in place; all geometry and drawing original.

## Tasks

- [x] T1 (S4) References and measures of the pictures. Route: inline.
- [x] T2 (S2, S3) Models: front, canopy bow and sills, sides, seat. Route: front and canopy inline, sides and seat delegated (L4). Commit 95a1173.
- [x] T3 (S1) Station, systems, faces, display pages; registered in `interior.gd`. Route: inline. Commit b6b43fa.
- [x] T4 (S2, S3) Baked light, tuning against the pictures, final bake. Route: inline. Commits 7a15e01, 95a1173.
- [x] T5 (S1, S5) Tests, and the tests that use the Gripen as sample of the common cockpit. Route: inline. Commit b6b43fa.
- [x] T6 (S5) Docs, frame time, whole suite, assessment. Route: inline. Commit e4911b7.

## Log

- L1 (2026-12-25, original request): "Lets do the Saab Grippen cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost. Make whatever change you need, 3d model, light, shadows, surfaces, etc. Have a look at the Grippen [two images] DCS manual for references if available or any other references."
- L2: The pictures: a photograph of a JAS 39C with English labels from above at dusk (1125x2000), and one with Swedish labels from lower down (984x1108).
- L3 References: the two pictures; a wider public-domain copy of the first one ([Flickr](https://live.staticflickr.com/4194/33607175423_51c8aaa336_b.jpg)) that shows the whole bow and both consoles; Saab's brochure ([Gripen - Have you got what it takes](https://mail.saairforce.co.za/seed/public/files/aircraft_files/21/Gripen%20-%20Have%20you%20got%20what%20it%20takes.pdf)) for the names of the displays. There is no official DCS Gripen and no public manual of it.
- L4 Writer reason for the sides and the seat: parallel units with their own files, built while the front and the canopy are written inline.
- L5 Measures: the cameras of both photographs were solved together from 80 keys of the displays (2 px). In millimetres from the eye (right, down, forward): side displays at (±201, 270, 640) leaning 26 degrees, the middle one at (0, 375, 580) leaning 31, glass 157 by 211; head-up panel 214 wide between 88 and 201 down, its glass from 92 up to 95 down; quarter panels from 435 down at 630 forward to 622 down at 460 forward; console tops 690 down; stick hats 390 down, 500 forward; cushions 590 down at 378 forward. The bow stands 20 mm higher than measured, which leaves more sky in view.
- L6 The first pictures showed the sea through a slit along the canopy sill, between the gutter and the tube. A floor skin closes it, and `gripen_cockpit.gd` looks for such holes with rays from the pilot's eye.
- L7 Colors were measured against both photographs and raised: they are lighter than in the older cockpits. `LIFT` in `cockpit_light.py` got rows for the Gripen; the rows of the other jets did not change.
- L8 The final light is baked one part per process. All four parts in one process went over 4.2 GB after the first one and the memory limit ended it.
- L9 The endurance stands on the map page where the photograph shows a fuel code nobody could explain.
- L10 The first final light still showed stepped patches on the head pads and dark dashes along the sills: `light_map.py` cut both into many charts. The pads are nylon now and the sills `Rolled sill`, both in `DRAPED`. The canopy, the sides and the seat were modelled and baked again. Rebuilt with the changed script, `typhoon_canopy.glb`, `typhoon_seat.glb` and `tomcat_seat.glb` stay the same byte for byte.
- L11 Cushions and consoles were too blue and the cushions shone at night: new colors, and a row in `FAINT`.
- L12 Checks: `gripen_cockpit` and `gripen_light` pass. The light test failed twice before: the keypad got too little skylight in the first coarse bake, and `Anodized sill` was missing from the paints. Median frame time at 1920x1080: Gripen 15.2 ms, Typhoon 16.5 ms, Raptor 14.1 ms.
- L13 Whole suite: 280 of 280 tests pass in 13 min 53 s. Assessment of 5e1df2a..e4911b7 (committed): medium, review not due (`under_budget`).
