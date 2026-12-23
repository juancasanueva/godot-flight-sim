# Tomcat cockpit: a working F-14A front seat

Objective: replace the simple F-14 dashboard (id `Tomcat`) with a modelled, working pilot's cockpit at the level of the F-15E's and the F-15EX's. Branch `feat/tomcat-cockpit`, base `e5f3206`, delivery ask-on-risk (nothing is pushed without a request).
Tests: `godot --headless --path . -s tests/<name>.gd`; the full suite is `python3 -u tests/run.py`. Heavy jobs run under a 7 GB memory cap.

## Specs

- S1. "now lets do the f14A pilot cockpit [two pictures of the front seat]" The cockpit follows the pictures by viewing angle: a deep, round, riveted black bow with its fabric seal, a long mirror down each side and a wide one at the crown; the bright grab bar; two posts and the round glass in its ring; the ACM panel under the hood between the angle of attack and wing sweep tapes; a white panel with black round instruments; VDI and HSD in the middle; engine tapes, fuel panel; the sloping consoles with gear and hook handles and the DISPLAYS panel; pale walls.
- S2. "Find DCS manual reference" Heatblur's public F-14 manual (f14.manuals.heatblur.se) defines instruments, lights and symbols.
- S3. (assumption) The symbols are those of the F-14A: a head-up display with vertical speed, radar altitude, closing rate and target range scales; the VDI with its lit sky and ground plane, or the television camera; the HSD with the navigation rose, the repeated TID or the ECM display.
- S4. (assumption) The analog instruments work: speed and Mach number, both altimeters, vertical speed, standby horizon, bearing and distance, threat scope, engine tapes, oil, nozzles, hydraulics, fuel, load, clock, angle of attack, wing sweep, flaps, gear and control surfaces, station flags, rounds.
- S5. (assumption) Warning lights, caution panel, handles, stick and throttles follow the state of the jet. The sweep tape follows the wings of the model.
- S6. (assumption) Start-up (`Shift+6`), clicks at any time, `J`, `-`/`=`, night lighting and night vision work as in the other modelled cockpits.
- S7. (assumption) Every other cockpit keeps its look and behaviour. Readings are indications only. Geometry and drawing are original; the pictures and the manual are references for shape and position.

## Tasks

- [x] T1. References and layout by angle (S1, S2) — inline · 5ad3667
- [x] T2. Blender: canopy, panel, consoles, seat (S1) — inline · 5ad3667
- [x] T3. VDI and HSD pages (S3) — inline · 7129c89
- [x] T4. Head-up display, instruments, lamps, systems of two TF30 engines (S3, S4, S5) — inline · 7129c89
- [x] T5. Station, switches, start-up, test (S5, S6) — inline · b1c9c52, 7129c89
- [x] T6. Documentation, visual checks by day and night, frame rate, full suite (S1, S7) — inline · 0cca3bc

## Log

- L1 (2026-12-23, user, verbatim, with two DCS pictures of the front seat): "now lets do the f14A pilot cockpit [Image: 1267180251_F-14BreadyforTOonCAT1] [Image: f14b25541371-cockpit1] Find DCS manual reference"
- Research: the manual is public. The wide picture has a focal length of about 700 pixels and looks 21.4 degrees down; its instruments then come out at 98 mm on a panel 760 mm away that leans back 10 degrees.
- Writing stays inline: panel, faces and station share one set of coordinates.
- 2026-12-23: panel, consoles, canopy, seat, both displays, head-up display, dials, lights and start-up done. The seat script serves five aircraft; the other seats were rebuilt and compared (viper, warthog, hornet and eagle identical; strike not rebuilt).
- Pictures checked by day, afternoon and night, in a dogfight, damaged, and on approach with the gear down. A lit fire light looked almost unlit in daylight, so its glass now takes the colour of the light.
- Frame time at 1080p, median of three runs each: F-14A 15.5 ms, F-15E 15.8 ms.
- Full suite: 258 of 258 in 7 min 36 s under the 7 GB cap.
- 2026-12-23 (user, verbatim, with circled pictures of the approach view): "there are some gaps in the frame. [...] also, the canopy looks like its deformed in various places. look at the reference image I gave you"
- Cause and fix (T2, S1): the edges of the bow were traced by hand point by point, so the strips swelled and kinked. They were measured again in the wide picture and each is now one smooth law about a common hub, within about 10 pixels of it. The sills of the windscreen stopped short of the blade and of the glareshield; they now run on behind both. The big fasteners only show below the mirrors, as in the picture, and the canvas has a fine fray. `check_frame` in the test looks through the corners; it fails on the former model.
