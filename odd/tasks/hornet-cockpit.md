# Hornet cockpit: a working F/A-18F front seat

Objective: replace the simple Hornet dashboard with a modelled, working F/A-18F pilot's cockpit at the level of the F-16's and the A-10's. Branch `feat/hornet-cockpit`, base `8f1a592`, delivery ask-on-risk (nothing is pushed without a request).
Tests: `godot --headless --path . -s tests/<name>.gd`. Heavy jobs run one at a time under a 7 GB memory cap, and not while the user plays.

## Specs

- S1. "now lets do another cockpit. for the F18 [picture]" The panel follows the picture: touchscreen up-front display (UFCD) under the HUD, a display (DDI) on each side of it, the centre display (MPCD) low in the middle, the engine and fuel display (EFD) at its left, standby horizon, threat scope and three small dials at its right, centre stick, striped seat handle, pale blue-grey tub, canopy bow with mirrors.
- S2. "Get all the info you need to build an amazing F18F cockpit (for the pilot)" Layout, legends and symbols come from public references; the front seat only.
- S3. (assumption, as in the A-10) All fixed and moving parts are modelled by Blender scripts in `models/interior/`; displays, balls, map, targeting camera, glass and lighting come from the shared code.
- S4. (assumption) Three displays with pages in the Hornet's style: attack radar, horizontal situation with the moving map, stores, engines, checklist or flight controls, attitude and ATFLIR camera. The legends stand at the buttons. `-` and `=` turn the pages of the side displays.
- S5. (assumption) The UFCD, EFD, standby instruments, warning lights, master caution, gear handle, hook, stick and both throttles work and follow the state of the jet.
- S6. (assumption) The HUD is the Hornet's: boxed speed and altitude, heading scale on top, flight-path marker and ladder on the world, angle of attack, Mach and g on the left, bracket with the gear down.
- S7. (assumption) The start-up (`Shift+6`) and clicks at any time use the cockpit's own switches; `J` leans in.
- S8. (assumption) Mirrors, night lighting and night vision work, and nothing shakes or flickers far from the origin.
- S9. (assumption) The F-16C, Barak II, A-10C and the other cockpits keep their look and behaviour. Engine and fuel readings are indications only.

## Tasks

- [x] T1. References and layout (S1, S2) — research delegated, layout inline
- [x] T2. Blender: front panel, glareshield, HUD frame, bow and mirrors (S1, S3) — inline
- [x] T3. Blender: consoles, stick, throttles, seat (S1, S3) — inline
- [x] T4. Systems: twin F414 indications, cautions (S5, S9) — inline
- [x] T5. HUD, UFCD, EFD, standby instruments and lamps (S5, S6) — inline
- [x] T6. Display pages, third display (S4) — inline
- [x] T7. Switches, start-up, lean in, mirrors, night lighting (S7, S8) — inline
- [x] T8. Documentation, visual checks in day and night, full suite (S1, S9) — inline
- [x] T9. Run the headless suite in parallel with one command (L9) — inline, `0c172d1`, `7db1400`

T1–T8 are in `addf99e` (Blender kits), `e23207a` (shared cockpit code) and `e3b5c08` (the F/A-18F).

## Log

- L1 (2026-12-22, user, verbatim): "now lets do another cockpit. for the F18 [picture]. Get all the info you need to build an amazing F18F cockpit (for the pilot)" and, while work ran: "while you work, run the game so I can play".
- L2 (2026-12-22): Writing stays inline: panel, faces and station share one set of coordinates.
- L3 (2026-12-22): References: the picture; the public DCS F/A-18C Early Access Guide, Chuck's illustrated guide and the VRS Superbug pages for layout, legends and symbols; public Navy photographs of the canopy. Documents with distribution restrictions were not opened. All geometry and drawing is original.
- L4 (2026-12-22, user, verbatim): "I was plying on Paris". City blocks stayed in memory after they went out of reach, because a callback kept its owner alive. Fixed on its own in `7c1fe76` with `tests/city_release.gd`.
- L5 (2026-12-22, user, verbatim): "The F18 has a horizontal rear view mirror at the top of the canopy frame". Confirmed in the picture and added with a live view (S1, S8, T2).
- L6 (2026-12-22, user, verbatim): "Also the shape of the circular canopy frame does not look correct, specially at both bases", "it is not straight up", "it has a bend", "try anf find the DSC manuals", "there we can see the shape of the frame and of the miorrors". The bow was a straight-legged arch with flat mirrors. It is now almost circular, widest beside the mirrors, drawn in below them, leans forward by about 7 degrees and curls aft into the sill. The mirrors bend with it (S1, T2 reopened and closed).
- L7 (2026-12-22): Shared code changed for this: displays take any number of screens, `station.gd` takes the levers and the gear handle from the A-10, `glass_faces.gd` holds the head-up symbols of both jets, `optics.gd` gained tall and crown mirrors.
- L8 (2026-12-22, user, verbatim): "There is a problem with the distant building and the fog... the building are visible and look like floating. It happens in Paris, NY, and Rio... check it out". Buildings beyond 9.5 km faded to black, because `6782b2e` stopped passing the haze colour to the facades of every city but San Francisco. Fixed on its own, with `tests/city_haze.gd` (failed in four cities before the fix, passes in all five).
- L9 (2026-12-22, user, verbatim): "why do the test take so long to run (35mins) cant we run them faster?", then "yes" to a project script that runs them all with one command. Added `tests/run.py`: one process per test, as many at once as fit in 7 GB, slowest first. Its first full run, before it knew the memory each test needs, took 11 min 05 s against about 34 min in sequence.
- L10 (2026-12-22): 254 of 254 headless tests pass on the committed code. `flyby` and `performance` are rendered benchmarks and were not run.
- L11 (2026-12-22): Two native reviews, both granted by the user and approved: `0c172d1` and `7db1400`. The first led to the second commit: a hangup stops the tests, and `tests/offline_runner.py` checks the runner's verdicts. Open notes, not blocking: a run under `nohup` also stops when the terminal closes, and the notice about a missing memory cap has no test.
- L12 (2026-12-22): The second full run, with the measurements of the first, passed 254 of 254 in 7 min 04 s.
- L13 (2026-12-22, user, verbatim, with a screenshot of the left foot of the bow): "this does not look correct. it needs to be straight". The arch flared out to a sill that lay too far outboard, and its edge met the sill's 18 mm too high. The sill is now one straight line aft from the foot of the arch, as in the picture, and the arch narrows by 2% instead of 9% (S1, T2 reopened and closed). Checked in the game to both sides; the gear lever, hook and compass stay in view.
