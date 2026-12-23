# Strike cockpit: a working F-15E front seat

Objective: replace the simple Strike Eagle dashboard with a modelled, working F-15E pilot's cockpit at the level of the F-16's, the A-10's and the F/A-18F's. Branch `feat/strike-cockpit`, base `7ca3c78`, delivery ask-on-risk (nothing is pushed without a request).
Tests: `godot --headless --path . -s tests/<name>.gd`; the full suite is `python3 -u tests/run.py`. Heavy jobs run under a 7 GB memory cap.

## Specs

- S1. "lets do the F15E pilot cockpit. Make it stunning! [picture]" The panel follows the picture: up-front controller (UFC) with six red lines, side keys, keypad and knobs under a wide head-up display; a display (MPD) on each side of it; the colour display (MPCD) low in the middle; standby dials beside it; engine monitor and fuel gauge at the right; pale grey boards with black units; round canopy bow with rivets, three mirrors, lock/shoot lights, compass and grab handles.
- S2. "get all the info you need" Layout, legends and symbols come from public references; the front seat only.
- S3. (assumption, as in the F/A-18F) All fixed and moving parts are modelled by Blender scripts in `models/interior/`; displays, balls, map, targeting camera, glass and lighting come from the shared code.
- S4. (assumption) Three displays with pages in the F-15E's style, chosen with the keys around them. `-` and `=` turn the pages of the side displays.
- S5. (assumption) The UFC, engine monitor, fuel gauge, standby instruments, warning lights, master caution, gear handle, hook, stick and both throttles work and follow the state of the jet.
- S6. (assumption) The HUD is the F-15E's: heading scale on top, boxed speed with "C" at the left and height with "R" at the right, vertical speed scale, flight-path marker and ladder on the world.
- S7. (assumption) The start-up (`Shift+6`) and clicks at any time use the cockpit's own switches; `J` leans in.
- S8. (assumption) Mirrors, night lighting and night vision work, and nothing shakes or flickers far from the origin.
- S9. (assumption) The F-16C, Barak II, A-10C, F/A-18F, F-15EX and the other cockpits keep their look and behaviour. Engine and fuel readings are indications only.

## Tasks

- [x] T1. References and layout (S1, S2) — research delegated, layout inline
- [x] T2. Blender: front panel, glareshield, HUD frame, bow and mirrors (S1, S3) — inline — afa7811
- [x] T3. Blender: consoles, stick, throttles, seat (S1, S3) — inline — afa7811
- [x] T4. Systems: twin F100 indications, cautions (S5, S9) — inline — 88d4098
- [x] T5. HUD, UFC, engine monitor, fuel gauge, standby instruments and lamps (S5, S6) — inline — 043f59b
- [x] T6. Display pages (S4) — inline — 043f59b
- [x] T7. Switches, start-up, lean in, mirrors, night lighting (S7, S8) — inline — 6ead9d6, 1293d52
- [x] T8. Documentation, visual checks in day and night, full suite (S1, S9) — inline — 3f541d8

## Log

- L1 (2026-12-23, user, verbatim, with a picture of the front view): "lets do the F15E pilot cockpit. Make it stunning! [picture] get all the info you need"
- L2 (2026-12-23): Writing stays inline: panel, faces and station share one set of coordinates.
- L3 (2026-12-23, user, verbatim): "have a look at the DCS manual of the F15E". Legends, menu layout, caution captions, up-front controller lines and head-up symbols were compared with public DCS F-15E guides. Documents with distribution restrictions were not used. All geometry and drawing is original.
- L4 (2026-12-23, user, verbatim): "whyle you work, run the game so I can play". Done.
- Decision: the game's own combat overlay already draws the aiming circle, the target box and SHOOT, so the glass leaves them out.
- Decision: the missile tab and its frame stand elsewhere on these pages (`alarm_tab`, `alarm_frame`), clear of the legends; the other jets keep theirs.
- RED: `strike_systems` and `strike_cockpit` were written first and failed without the station. GREEN: both pass, with `hornet_cockpit`, `hornet_systems`, `cockpit_kit`, `cockpit_systems`, `cockpit_optics`, `viper`, `warthog_cockpit` and `combat_hud`.
- Visual checks: sunset, mid-morning, noon, night, menu, TF and ground radar over land, dogfight and a damaged jet.
- Full suite: 256 of 256 passed in 7 min 27 s (2026-12-23).
