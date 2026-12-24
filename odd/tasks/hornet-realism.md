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
- [x] T2 (S1-S4) Front: hood, panel, displays, touchscreen, head-up display, standby dials, quarter panels, pedestal. Route: inline.
- [x] T3 (S1-S4, S7) Canopy: windscreen arch, bow, mirrors, lights, compass, sills, handles. Route: inline.
- [x] T4 (S1-S4) Sides: consoles, throttles, stick, walls; seat. Route: inline.
- [x] T5 (S1, S5, S6) Station: materials, live faces, mirrors, lamps. Route: inline.
- [ ] T6 (S5) Bake the light. Route: inline.
- [ ] T7 (S1-S8) Checks by eye at several hours, frame time, tests, documents, whole suite. Route: inline.

## Log

- **L1** (2026-12-24) User request, verbatim: "Lets improve the visuals of the F18F cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost. Make whatever change you need, 3d model, light, shadows, surfaces, etc. Have a look at the F18F DCS manual for references if available or any other reference".
- **L2** (2026-12-24) References: the picture of 2026-12-22; photographs of the Commons categories "Cockpits of F/A-18E/F Super Hornet" and "Cockpit of F/A-18 Hornet"; the official DCS F/A-18C Early Access Guide, whose pictures show both vertical panels and both consoles (the public DCS catalogue has no F/A-18F). Shapes only: all geometry and drawing here is original.
- **L3** (2026-12-24) Shared code first, in commits of their own: e26c808 (small parts of the F-15EX front), 66fde89 (round heads and turned drawing), 2fdf06d (`stick_head()`), 4a10d44 (a coat for `pointer()`). After each one the models and printed sheets of the F-15E and the F-15EX came out byte-identical.
- **L4** (2026-12-24) Rebuilt all four models. `hornet_seat.py` is new; until now the seat came from `viper_seat.py -- hornet`. The rail that hid the gear handle keeps its place (S7), and its foot on the sill is one straight line.
- **L5** (2026-12-24) First pictures in the game: panels too dark in the shade, specks in the waffle cloth, white knobs, and the lens of STROBE green while off. Panels made lighter; the cloth is `Satin nylon`, which the light map keeps in one piece, and its weave ends before the cushion curls over; knobs greyer; plain lenses burn from a darker green.
- **L6** (2026-12-24) RED/GREEN: `hornet_cockpit` with the new `check_closed` failed in 1 of 24489 directions; the ray met the seam between two triangles of the wall of the desk exactly (a nudge of 0.2 mm hits it). The seam moved 3 mm; passes.
- **L7** (2026-12-24) Clean-up: `viper_seat.py` without the old Hornet seat (the other three seats byte-identical); `optics.gd`, `station.gd` and `interior.gd` without the bent glass, `MIRRORS`, `mirror` and `crown`, which only the old Hornet needed. The seven cockpit tests that look at mirrors pass.
