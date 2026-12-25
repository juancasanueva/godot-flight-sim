# Eurofighter Typhoon cockpit

New modelled cockpit for the Eurofighter, aircraft id `Typhoon`, with baked light and working displays, at the level of the other eleven.
Branch `feat/typhoon-cockpit` from main 965030a. Delivery `ask-on-risk`, forecast ~4000 authored lines plus models and light sheets. Tests: `python3 tests/run.py`, `tests/typhoon_cockpit.gd`, `tests/typhoon_light.gd`.

## Specs

- S1: "Lets do the Eurofighter cockpit.": the pilot's seat of the Eurofighter gets its own modelled cockpit in place of the common dashboard, with working displays, keypads, head-up display, warning panel, lights and start-up switches, like the other modelled cockpits.
- S2: "I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost." The eight attached pictures are the reference for the layout and the materials (L2).
- S3: "Make whatever change you need, 3d model, light, shadows, surfaces, etc."
- S4: "Have a look at the Eurofighter DCS manual for references if available or any other references."
- S5 (standing): the other cockpits, cities and missions keep their behaviour; memory limit in place; all geometry and drawing original.

## Tasks

- [x] T1 (S4) References and measures of the pictures. Route: inline.
- [x] T2 (S2, S3) Models: front, canopy bow and sills, sides, seat. Route: front and canopy inline, sides and seat delegated (L3).
- [x] T3 (S1) Station, systems, faces, display pages; registered in `interior.gd`. Route: inline.
- [x] T4 (S2, S3) Baked light, tuning against the pictures, final bake. Route: inline. Commit: 84030f4.
- [x] T5 (S1, S5) Tests, and the tests that use the Eurofighter as sample of the common cockpit. Route: inline. Commit: 8a8b355.
- [x] T6 (S5) Docs, frame time, whole suite, assessment. Route: inline. Commits: 67963c1, ef2b3bf.

## Log

- L1 (2026-12-25, original request): "Lets do the Eurofighter cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost. Make whatever change you need, 3d model, light, shadows, surfaces, etc. Have a look at the Eurofighter [eight images] DCS manual for references if available or any other references."
- L2: The pictures: a photograph of a real single-seat cockpit from above (1331x2000), an evening view of the DCS cockpit from the pilot's eye, two grey renders of its panel and stick, a photograph of a cockpit under maintenance, two other simulator models, and a front view of a bare cockpit model with both consoles.
- L3: Writer reason for the sides and the seat: parallel units with their own files, built while the front and the canopy are written inline.
- L4 (2026-12-25, user, while the front was being drawn): "The circular frame looks a bit wierd. It has to be more circula I think." with a picture of a bare front view, then "also thiner". The bow is now a true circle and about half as wide; it was shown in the game the same day.
- L5 References: the eight pictures of the user, two public photographs, and the public manual of a flight simulator add-on ([CJ Simulations Eurofighter Typhoon](https://downloads.justflight.com/products/JFF003773/CJSimulations_EurofighterTyphoon_Manual.pdf)) for the names and contents of the pages. There is no public DCS manual of this jet. Copies of the real manuals on public archives carry a restriction marking and were not opened.
- L6 The weave of the seat cloth got lost as geometry, because the light of the edges smooths away anything finer than its samples. It is a relief of its own now (`waffle_map.py`, layer `WAFFLE` in `craft.gd`).
- L7 The first run of `typhoon_cockpit.gd` found three faults: keys at the outer corners of the side displays answered as their neighbours, because the place of a click was measured without perspective (`_place()` is now separate in `station.gd`, and exact in `typhoon.gd`); rays along the seams of the console walls left through the open end of the box (second skin added); and the range on its key was one frame behind in the test itself.
- L8 Differential check against 965030a over all 18 aircraft: parts, transforms, triangle counts, paint parameters and the answers to 4608 clicks each are the same for the other 17; only the Typhoon differs.
- L9 Commits: 84030f4 (models and light), e002dda (displays), 8a8b355 (station and tests), 67963c1 (docs). Final light 40@2048 for all four parts.
- L10 Independent verifier (high-risk item 3, `station.gd` is shared): the other cockpits unchanged, no blockers, five small findings, all corrected in ef2b3bf: ground pages did not appear on a carrier deck (72 ft up), the figures "1.25" and "3.75" of the attack scale were cut off, the steering line of the data window ran into its star, the right display kept its old page after a restart during a missile view, and the README named fuel on the ACUE page. The new cases failed on the old `typhoon.gd` and pass now.
- L11 Whole suite: 273 of 274. The failure, `typhoon_light`, expected lettering on the canopy, which has none; the test now declares it, as the one of the F-16 does. After ef2b3bf the ten related tests were run again and pass; the whole suite was not repeated.
- L12 Median frame time at 1920x1080 in the cockpit: Typhoon 14.2 ms, Raptor 13.7 ms, Eagle 15.5 ms (the first jet of the run, a Typhoon too, gave 17.6 ms while the game was still warming up). Assessment of 965030a.. (committed): medium, review not due (`under_budget`).
- L13 Seen, not part of this work: in all modelled cockpits a click while looking backward can answer as a display key, because `touch()` does not leave out points behind the camera. The Eurofighter already does.
