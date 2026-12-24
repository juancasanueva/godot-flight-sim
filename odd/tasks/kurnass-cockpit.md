# F-4E (Kurnass) cockpit

New modelled front cockpit for the F-4E, aircraft id `Kurnass`, with baked light and working instruments, at the level of the other eight.
Branch `feat/kurnass-cockpit` from main 76e75cc. Delivery `ask-on-risk`, forecast ~4000 authored lines plus models and light sheets. Tests: `python3 tests/run.py`, `tests/kurnass_cockpit.gd`, `tests/kurnass_light.gd`.

## Specs

- S1: "Lets do the F4E cockpit": the pilot's seat of the F-4E gets its own modelled cockpit in place of the common dashboard, with working instruments, radar scope, warning receiver, gunsight, lights and start-up switches, like the other modelled cockpits.
- S2: "I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost." The attached picture is the reference: worn black canopy bow with studs, three large mirrors, flat windscreen with gunsight glass, radar scope under its hood, round dials on black and grey panels, engine gauges in pairs at the right, striped yellow and black canopy handle, red gear wheel at the left.
- S3: "Make whatever change you need, 3d model, light, shadows, surfaces, etc."
- S4: "Have a look at the F4E DCS manual for references if available or any other references."
- S5 (standing): the other cockpits, cities and missions keep their behaviour; memory limit in place; all geometry and drawing original.

## Tasks

- [x] T1 (S4) References and measures of the picture. Route: inline.
- [x] T2 (S2, S3) Models: front, canopy with mirrors, sides, seat. Route: front and canopy inline, sides and seat delegated (L3). Commit: da326b2.
- [x] T3 (S1) Station, systems, faces, scope pages; registered in `interior.gd`. Route: inline. Commits: e4fc348, 59c2831, da326b2, c94b583.
- [x] T4 (S2, S3) Baked light, tuning against the picture, final bake. Route: inline. Commit: da326b2.
- [x] T5 (S1, S5) Tests, and the tests of other jets that used the common cockpit of the F-4E. Route: inline. Commits: 80eac64, da326b2, db45019.
- [x] T6 (S5) Docs, frame time, whole suite, assessment. Route: inline. Commit: d846011.

## Log

- L1 (2026-12-24, original request): "Lets do the F4E cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost. Make whatever change you need, 3d model, light, shadows, surfaces, etc. Have a look at the F4E DCS manual for references if available or any other references." with one picture (DCS F-4E front seat, straight ahead, 2000x1125).
- L2: The DCS F-4E manual is public (https://f4.manuals.heatblur.se): 159 pictures of the front cockpit and the text of every panel, used as reference only.
- L3: Writer reason for the sides and the seat: parallel units with their own files, built while the front and the canopy were written inline. The parent checked them against the picture and tuned their paints.
- L4: The picture is taken from the pilot's eye looking about 11 degrees down, which is the default view of this cockpit (`LOOK_DOWN` .19). Paints and the lift of the darkest places (`LIFT`) were tuned part by part until patches of the game picture matched those of the reference.
- L5: The gunsight computes its lead as `sight.gd` does. RED in `kurnass_cockpit`: the dot did not lead in a turn, because `Quaternion.get_axis()` has no unit length for the small turn of one frame. Twice the vector part is the turn itself.
- L6: The F-4E was the sample of the common cockpit in nine tests; the Mirage takes that place. The dashboard, the trim kit station and the guards that only the F-4E used are gone.
- L7: Holes: three positions of the head, no direction below the rails shows the world. One gap beside the engine gauges was closed with a dark plate.
- L8: 13 related tests passed with draft light (`kurnass_cockpit`, `kurnass_light`, `cockpit_kit`, `cockpit_optics`, `cockpit_systems`, `fulcrum_cockpit`, `flanker_cockpit`, `hornet_cockpit`, `kurnass`, `tomcat_cockpit`, `strike_cockpit`, `warthog_cockpit`, `fulcrum_light`).
- L9: Final light at 40 samples and 2048 pixels for the four parts. Compared with the picture again by day, at night and in a dogfight.
- L10: The picture of the camera burned out on the green tube: `modulate` does not reach `viper_infrared.gdshader`, which writes the colour itself. The shader has a `level` now, 1 for everybody else. The same `modulate` line in the pages of the F-14, F-15E and F-15EX has no effect either; those pages stay as they are.
- L11: Frame time at 1920x1080: F-4E 16.3 ms, F-14 16.2 ms, Su-35 17.1 ms.
- L12: Whole suite: 269 of 270. `aircraft_live` stopped at a script error, because it still looked for the common dashboard in the F-4E; corrected (db45019), and it passes.
- L13: `gentle-ai review assess` on 76e75cc..: medium, `review_due` false (`under_budget`).
- L14: Independent verifier, because shared code changed (high-risk item 3). Seventeen other aircraft: 135,329 lines of nodes, meshes and materials when freshly selected and 200,701 after flying, no difference. Nothing removed was in use. It found a defect of the F-4E: the dot of the gunsight shook at any rate other than 60 frames a second, 6.7 to 17.9 mil per frame, because the turn rate came from the frames of the screen. RED in `kurnass_cockpit` (0.0071 rad at 144 frames a second); GREEN after the sight took the rounds that `sight.gd` records (466e9e4, c94b583). Both dots now agree within 2 pixels.
- L15: Recheck by the verifier, limited to the gunsight: 0.17 px per frame at 60, 75, 120, 144 and 240 frames a second, as the other sight; the two dots 0.04 px apart; `path`, `aim` and `bore` of `sight.gd` byte-identical with the base over 840 steps. One leftover, a single frame with the weapon selected before, corrected (ec8a422).
- L16: Whole suite on ec8a422: 270 of 270 tests passed in 10 min 52 s.
- Next step: push and merge, when the user asks.
