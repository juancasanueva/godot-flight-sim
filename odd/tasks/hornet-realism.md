# F/A-18F cockpit realism

Objective: make the F/A-18F front cockpit look close to a photograph, with the baked light of the F-15EX, F-15E, F-14A, A-10, F-16 and MiG-29 and rebuilt models. Branch `feat/hornet-realism` from `main` (10a4d41).
Delivery: `ask-on-risk`; push and merge only when the user asks.
Tests: `python3 -u tests/run.py --memory 7 <names>`; whole suite under a 7 GB memory limit.

## Specs

- **S1** User: "Lets improve the visuals of the F18F cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost." No screenshots came with this message; the picture the user gave for this cockpit on 2026-12-22 (wide view of a Super Hornet front seat) stands in for them.
- **S2** User: "Make whatever change you need, 3d model, light, shadows, surfaces, etc."
- **S3** User: "Have a look at the F18F DCS manual for references if available or any other reference".
- **S4** (assumption) Shapes and colours follow that picture, photographs of real Super Hornets and Hornets, and the consoles in the public DCS F/A-18C guide: pale blue-grey enamel worn at its edges, dark units with bright chipped rims, screws everywhere, toggles with orange boots, pale fluted knobs, grey display keys with a white bar, waffle-weave olive cushion, striped handles.
- **S5** (assumption) Light: skylight, bounced sunlight and lamps are baked; the sun casts live shadows.
- **S6** (assumption) Everything that worked keeps working: displays, touchscreen, engine display, threat scope, cautions, standby horizon, head-up display, clickable controls, start-up, lamps, night view, combat. The other cockpits keep their look; frame time stays close to that of the F-15EX.
- **S7** Earlier corrections of the user on this cockpit stay: "The F18 has a horizontal rear view mirror at the top of the canopy frame"; the bow "is not straight up", "it has a bend"; about its foot on the sill: "this does not look correct. it needs to be straight".
- **S8** (assumption) No direction below the rails of the canopy shows the world outside, from any position of the head.

## Tasks

- [x] T1 (S1, S3, S4) Look for references and measure them. Route: inline.
- [x] T2 (S1-S4) Front: hood, panel, displays, touchscreen, head-up display, standby dials, quarter panels, pedestal. Route: inline. Commit: 4ba9202.
- [x] T3 (S1-S4, S7) Canopy: windscreen arch, bow, mirrors, lights, compass, sills, handles. Route: inline. Commit: 4ba9202.
- [x] T4 (S1-S4) Sides: consoles, throttles, stick, walls; seat. Route: inline. Commit: 4ba9202.
- [x] T5 (S1, S5, S6) Station: materials, live faces, mirrors, lamps. Route: inline. Commit: 4ba9202.
- [x] T6 (S5) Bake the light. Route: inline. Commit: 4ba9202.
- [x] T7 (S1-S8) Checks by eye at several hours, frame time, tests, documents, whole suite. Route: inline. Commits: 4ba9202, aae68b9.

## Log

- **L1** (2026-12-24) User request, verbatim: "Lets improve the visuals of the F18F cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost. Make whatever change you need, 3d model, light, shadows, surfaces, etc. Have a look at the F18F DCS manual for references if available or any other reference".
- **L2** (2026-12-24) References: the picture of 2026-12-22; photographs of the Commons categories "Cockpits of F/A-18E/F Super Hornet" and "Cockpit of F/A-18 Hornet"; the official DCS F/A-18C Early Access Guide, whose pictures show both vertical panels and both consoles (the public DCS catalogue has no F/A-18F). Shapes only: all geometry and drawing here is original.
- **L3** (2026-12-24) Shared code first, in commits of their own: e26c808 (small parts of the F-15EX front), 66fde89 (round heads and turned drawing), 2fdf06d (`stick_head()`), 4a10d44 (a coat for `pointer()`). After each one the models and printed sheets of the F-15E and the F-15EX came out byte-identical.
- **L4** (2026-12-24) Rebuilt all four models. `hornet_seat.py` is new; until now the seat came from `viper_seat.py -- hornet`. The rail that hid the gear handle keeps its place (S7), and its foot on the sill is one straight line.
- **L5** (2026-12-24) First pictures in the game: panels too dark in the shade, specks in the waffle cloth, white knobs, and the lens of STROBE green while off. Panels made lighter; the cloth is `Satin nylon`, which the light map keeps in one piece, and its weave ends before the cushion curls over; knobs greyer; plain lenses burn from a darker green.
- **L6** (2026-12-24) RED/GREEN: `hornet_cockpit` with the new `check_closed` failed in 1 of 24489 directions; the ray met the seam between two triangles of the wall of the desk exactly (a nudge of 0.2 mm hits it). The seam moved 3 mm; passes.
- **L7** (2026-12-24) Clean-up: `viper_seat.py` without the old Hornet seat (the other three seats byte-identical); `optics.gd`, `station.gd` and `interior.gd` without the bent glass, `MIRRORS`, `mirror` and `crown`, which only the old Hornet needed. The seven cockpit tests that look at mirrors pass.
- **L8** (2026-12-24) Final light, 40 samples at 2048 pixels, all four parts; the scripts still build the same bytes after tidying. Looked at 9, 11, 16.5, 17.3 and 22 h, ahead, up, down, to both sides and back, in a dogfight with a lock and during the start-up: no gaps, no engine errors. Frame time (two rounds): F-15EX 18.2 ms, F/A-18F 17.0 ms.
- **L9** (2026-12-24) Commits: 4a10d44 (shared), 4ba9202 (cockpit), aae68b9 (clean-up). Native assessment of 10a4d41..aae68b9: `medium`, `review_due` false (`under_budget`), so no review was started.
- **L10** (2026-12-24) Whole suite on aae68b9: 267 of 267 tests passed in 9 min 46 s. Risk: item 3 (the mirror code of `optics.gd` and the Blender kits serve other jets).
- **L11** (2026-12-24) Checks for that risk: a headless probe through 18 aircraft in three orders gives the same visible mirrors at 4ba9202 and aae68b9 (483 lines, identical); one independent read-only verifier confirmed the mirrors, the removed names, the other three seats and the shared Blender code, with six cockpit tests passing. No defect. Next: the user tries it in the game; push and merge on request.
- **L12** (2026-12-24) User, with a circled screenshot of the foot of the bow: "is this correct? looks like there is a missing piece there". It was not: the outer rail and the seal ended in the air beside the bow. In photographs the frame of the canopy curls up into the bow with a rounded corner. `corner()` in `hornet_canopy.py` now sweeps the outer sections along the foot of the bow and tapers them into its edge. RED/GREEN: `check_corners` in `hornet_cockpit` failed at all ten places on the old model and passes. The first try left a hairline crack at the edge of the bow; its first line now runs under the face of the bow. New final light for the canopy; seen at 11 and 16.5 h on both sides.
