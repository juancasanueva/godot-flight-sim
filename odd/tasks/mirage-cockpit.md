# Mirage 2000 cockpit

New modelled cockpit for the Mirage 2000, aircraft id `Mirage`, with baked light and working instruments, at the level of the other fifteen.
Branch `feat/mirage-cockpit` from main 5bef541. Delivery `ask-on-risk`, forecast ~4500 authored lines plus models and light sheets. Tests: `python3 tests/run.py`, `tests/mirage_cockpit.gd`, `tests/mirage_light.gd`.

## Specs

- S1: "Lets do the Mirage2000 cockpit": the pilot's seat of the Mirage 2000 gets its own modelled cockpit in place of the common dashboard, with working instruments, radar display, head-up display, keys, lamps, lights and start-up switches, like the other modelled cockpits.
- S2: "very realistic like all the others": detail, materials and baked light of the last cockpits; no sheets that flicker, no gaps, readable displays in low sun.
- S3: the seven attached pictures are the reference for layout, shapes and colours (L2). Labels in French, as most of them show.
- S4 (standing): the other cockpits, cities and missions keep their behaviour; the Mirage stays without weapons; memory limit in place; all geometry and drawing original, no brand names on parts.

## Tasks

- [x] T1 (S3) References and measures of the pictures. Route: inline.
- [x] T2 (S2, S3) Models: front with head-up display and pedestal, canopy bow with sills and mirror, sides, seat. Route: front and canopy inline, sides and seat delegated (L4).
- [x] T3 (S1) Station, systems, faces, radar display pages; registered in `interior.gd`. Route: inline.
- [x] T4 (S2, S3) Baked light, tuning against the pictures, overlap check, final bake. Route: inline.
- [x] T5 (S1, S4) Tests, and the tests that use the Mirage as sample of the common cockpit. Route: inline.
- [x] T6 (S4) Docs, frame time, whole suite, assessment. Route: inline.

## Log

- L1 (2026-12-26, original request): "Lets do the Mirage2000 cockpit, very realistic like all the others." with seven pictures (2023-11-26_15-53-12.png, 85760f8cd702f78cb65dff5fc84daaac-772866471.jpg, ea2e82c1bb3aa59613bb3051d55b41ad-2715114672.jpg, maxresdefault-1164365968.jpg, maxresdefault-2886476993.jpg, Screen_210123_235258.png, Screen_240402_211143-3895190829.jpg).
- L2: The pictures (1280x720 to 2000x1125, a simulator's M-2000C): a triangular panel under two straight shield edges, the head-up display on two dark arms with its grey box in front, a portrait radar display in the middle, round dials with white print, green text windows of the armament panel, a round warning scope, white sills with a placard and round holes, a red canopy lever, a red ribbed throttle, a thick round bow with hexagonal bolts and one wide curved mirror.
- L3 References: names, positions and use of every switch and lamp from the public guide of that simulator's module ([chucksguides.com](https://chucksguides.com/aircraft/dcs/m-2000c/), 393 pages); looked at only. The bow of the local airframe model leans 20 degrees forward at its top.
- L4 Writer reason for the sides and the seat: parallel units with their own files, built while the front and the canopy are written inline.
- L5 Measures: the cameras of three pictures were solved together from twelve points of the panel (1.7 pixels off on average), with a radar glass 127 mm wide. In millimetres from the eye (right, down, forward): panel leans back 18 degrees through 433, 606; radar glass ±64 from 433 to 557; shield feet ±345, 410, 515; console decks from ±260 to ±400, 660 down at the front and 690 behind; upright boards at their front ends; sill rail from ±302, 527, 579 to ±345, 487, 319; bow a circle about 435 round with its centre 385 down, 350 ahead at the feet.
- L6 (2026-12-26, user, sent while the light was tuned): "the circula frame is not regular and has some holes". The rings of the bow are true circles about one middle now, and nothing shows through; `check_bow` in `tests/mirage_cockpit.gd` measures both.
- L7 (2026-12-26, user): "The back view does not look right. The mirage 2000 was a back wall". True: in the reference a riveted wall fills the arch from the sills to the crown. `bulkhead_()` in `mirage_seat.py` closes it, with a doubler along the ring, two loudspeaker grilles, a pipe, shelves and mounts; the beam across the opening left `rear()` of `mirage_canopy.py`. `check_wall` looks at it from three places of the head.
- L8 Overlap check: two ribs of the ledge shared a post drawn twice, the deck behind the seat and its lip shared a plane, a duct ended twice in one place, two covers of the test panel overlapped. All apart now.
- L9 Rays of the engine (`TriangleMesh.intersect_ray`) miss very small triangles, so `check_closed` works in millimetres; the slits that it reported before were not real.
- L10 The rows of the Mirage left `dashboard.gd` and `trim_kit.gd`. A comparison of the drawn dashboards before and after gives the same for Flagon, Felon, Widow and Strike.
- L11 Checks: final bake 40@2048; whole suite 288 of 288 in 15 min; frame time 16.6 to 16.8 ms beside 16.7 to 17.6 of the Su-57 and 16.6 to 17.2 of the Su-35 in the same run.
- L12 Commits: b134816 test helpers, 603c329 models and light (T2, T4), 7288e4b horizon ball and mirrors shared by all cockpits, 481a045 station and tests (T3, T5), 9f03a8f docs (T6).
- L13 Risk of 7288e4b: item 3 (every cockpit uses the ball and the mirrors). The ball of main and of the branch give the same picture in 24 poses, to one level of 255; an independent verifier passed the balls, the mirrors over 69 changes of aircraft, the single mirror of the Mirage and the removed rows. Risk of the rest: none. Assessment of the branch: medium, no review due (`under_budget`).
