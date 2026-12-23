# Eagle II cockpit: a working F-15EX front seat with one large touchscreen

Objective: replace the simple F-15EX dashboard (id `Eagle`) with a modelled, working pilot's cockpit at the level of the F-15E's. Branch `feat/eagle-cockpit`, base `3474aa6`, delivery ask-on-risk (nothing is pushed without a request).
Tests: `godot --headless --path . -s tests/<name>.gd`; the full suite is `python3 -u tests/run.py`. Heavy jobs run under a 7 GB memory cap.

## Specs

- S1. "lets now do the F15EX. [picture] It has a large screen display." The cockpit follows the picture: a plain round canopy bow without mirrors, a narrow head-up display between two posts, a keypad panel at its foot, one large display with a strip of status boxes on top, three large and five small windows; armament panel, standby display and landing gear at the left; master modes, tall engine/fuel/hydraulics display, jet fuel starter and caution lights at the right; dark grey panels, olive cushion, yellow handles.
- S2. "HAve a look if you can find DCS manual on this aurcraft" There is no official DCS F-15EX, so no manual; only third-party mods. Page symbols follow the public DCS F-15E guides, the picture and Boeing test pilots' public descriptions.
- S3. (assumption) The windows are live and work by touch: tap a small window to swap it with the selected large one, tap legends to choose pages, tap SSB to change between the eight, five and two window formats that Boeing's pilots describe.
- S4. (assumption) New pages for what the F-15E does not have: navigation camera with head-up symbols (N-F), flight controls (FCS), infrared search (IRST), electronic warfare (EW-P) and the merged picture (SIT-P).
- S5. (assumption) The status strip, engine display, standby display, caution lights, gear handle, stick and throttles follow the state of the jet.
- S6. (assumption) Start-up (`Shift+6`), clicks at any time, `J`, `-`/`=`, night lighting and night vision work as in the other modelled cockpits.
- S7. (assumption) The F-15E and every other cockpit keep their look and behaviour. Readings are indications only. Geometry and drawing are original.

## Tasks

- [x] T1. References and layout (S1, S2) — inline — 5f19c6d
- [x] T2. Shared F-15 parts: station, panel kit and tray kit (S7) — inline — f8127b0
- [x] T3. Blender: panel, canopy, consoles, seat (S1) — inline — 5f19c6d
- [x] T4. Large display: formats, touch, status strip (S1, S3, S5) — inline — 4e27f33
- [x] T5. New pages (S4) — inline — 4e27f33
- [x] T6. Head-up display, engine and standby displays, lamps, switches, start-up (S5, S6) — inline — 4e27f33, ba02202
- [x] T7. Documentation, visual checks by day and night, frame rate, full suite (S1, S7) — inline

## Log

- L1 (2026-12-23, user, verbatim, with a picture of the front seat at dusk): "lets now do the F15EX. [Image: Advanced-cockpit] It has a large screen display. HAve a look if you can find DCS manual on this aurcraft"
- Research: Boeing pilots describe "an eight-window display, a five-window display, or two large displays" (twz.com), a 10x19 inch touch display in both seats, and a head-up display narrower than the F-15E's.
- Writing stays inline: panel, faces and station share one set of coordinates.
- L2 (2026-12-23, user, verbatim): "I dont like the circular frame. It looks very think and the shape is not exactly the same as in the Boing picture" Measured by angle, the bow covered about 11 degrees against 4.5 in the picture, because the pilot saw its whole depth. The F-15EX got its own slim, round bow; the jettison egg and the DRF button shrank to the picture's size.
- The F-15E's GLBs rebuilt from the shared scripts have the same geometry and materials as before.
- Full suite: 257 of 257 passed (7 min 41 s). Viewed by day, dusk and night, and damaged in a dogfight. T7 still open: frame rate against the F-15E.
- L3 (2026-12-23, user, verbatim, with a circled screenshot of the foot of the bow): "This does not look right. compare it to the Boing image" Bow and sill are now one casting with the gusset, pocket and hole of the picture (c0e78a3). F-15EX, F-15E and cockpit kit tests pass; the F-15E models are unchanged.
- Frame time at 1920x1080 in level flight over San Francisco, three alternating rounds of 240 frames: F-15E 15.2 ms median and 17.2 ms p95, F-15EX 16.5 ms and 17.5 ms. After the canopy fix the user said "perfect" (2026-12-23). T7 closed.
