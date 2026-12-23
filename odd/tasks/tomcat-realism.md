# F-14A cockpit realism

Objective: make the F-14A cockpit look close to a photograph, with the baked light of the MiG-29, F-16, A-10 and F-15E and rebuilt models. Branch `feat/tomcat-realism` from `main` (a704efc).
Delivery: `ask-on-risk`; push and merge only when the user asks.
Tests: `python3 -u tests/run.py --memory 7 <names>`; whole suite under a 7 GB memory limit.

## Specs

- **S1** User: "Lets improve the visuals of the F14 cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost." The two screenshots show the DCS F-14B front seat: the panel close up on the catapult of a carrier, and the whole cockpit in flight with the canopy bow and its three mirrors.
- **S2** User: "Make whatever change you need, 3d model, light, shadows, surfaces, etc."
- **S3** User: "Have a look at the F14 DCS manual for references."
- **S4** (assumption) Shapes and colours follow the screenshots: navy enamel displays with chipped edges, dirty off-white panel, dark instrument cases with turned bezels, grained blue grey hood with worn piping, black riveted bow with its fabric seal, chromed grab bar, black posts with lamps and wires, pale blue knee frames with circuit breakers, white square keys, white gear handle, striped handles, black stick with red buttons.
- **S5** (assumption) Light: skylight, bounced sunlight and lamps are baked; the sun casts live shadows; the speed blur leaves the panel alone.
- **S6** (assumption) Everything that worked keeps working: both displays, the tapes, dials, flags and lamps, clickable controls, start-up, night view, mirrors, combat. The curves of the bow stay as the user approved them. The other cockpits keep their look; frame time stays close to that of the F-15E.
- **S7** (assumption, from the F-15E and A-10: "we can see through") No direction below the rails of the canopy shows the world outside.

## Tasks

- [x] T1 (S1, S3, S4) Study the screenshots and the manual: materials and shapes that the present model lacks. Route: inline.
- [x] T2 (S1-S4) Front: panel, displays, instruments, air combat panel, hood, pedestal. Route: inline.
- [x] T3 (S1-S4, S6) Canopy: bow, mirrors, posts, combining glass, sills. Route: inline.
- [x] T4 (S1-S4, S7) Sides: knee boards, consoles, throttles, stick, walls; seat. Route: inline.
- [x] T5 (S1, S5, S6) Station: materials, live faces, tubes, ball, lamps. Route: inline.
- [x] T6 (S5) Bake the light. Route: inline.
- [x] T7 (S1-S7) Checks by eye at several hours, frame time, tests, documents, whole suite. Route: inline.

## Log

- **L1** (2026-12-23) User request, verbatim: "Lets improve the visuals of the F14 cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost. Make whatever change you need, 3d model, light, shadows, surfaces, etc. Have a look at the F14 DCS manual for references. [two images]" Images: 1267180251_F-14BreadyforTOonCAT1, f14b25541371-cockpit1-2841357527.
- **L2** Route of T1-T7: inline, no writer reason; the four models share one station and one bake.
- **L3** (2026-12-23) User added four more pictures without text (dcs-heatblur-f-14a-early-update-02, dcs-world-f-14-tomcat-2, f-14-cockpit-detail3, pic1: right panel in the sun, view from the right along the bow, instruments with red back lighting at dusk, both consoles) and: "also, have a look at DCS F14 manuakls". About 80 close-ups of the public DCS F-14 manual are the reference for the consoles, handles, stick and throttles.
- **L4** T1 done: materials and shapes listed from the six pictures and the manual. T2 and T3 written: `tomcat_front.py` and `tomcat_canopy.py` rebuilt in high detail; shared helpers of the F-15E front moved to `front_craft.py`.
- **L5** T4 and T5 written: `tomcat_sides.py` rebuilt on `tray_craft.py`, new `tomcat_seat.py`, `tomcat.gd` moved to `crafted_station.gd`. Coarse bake and looks at 11, 16 and 19.6 h: the wide view and the view on the catapult match the screenshots, dusk shows red lettering. Fixed after the looks: hidden circuit breakers, grey band outside the window line, blank slot of the right beam, indexer lit at rest, brown bow, dark drums of the thumbwheels, floor scratches, tops of the shoulder straps. Final bake at 40 samples and 2048 pixels started.
- **L6** The new light test found that the windows of the consoles got no light: `tray_kit.screen()` gives them a paint that the bake leaves out. They now have an opaque one. The pane of the head-up display faced forward, so the engine never drew it, on `main` either; it now faces the pilot and tints the view as in the screenshots. Sides and canopy are baked again after the first run.
- **L7** The `tomcat` branch of `viper_seat.py` is gone; the seats of the other five jets come out byte for byte the same, and so do the panels of the F-16, A-10, MiG-29 and F-15E and the canopies of the F-15E and A-10, which share `front_craft.py`. Looks in combat, after a hit, on approach, at start-up and at 22 h.
- **L8** Final light: 40 samples at 2048 pixels; sides and canopy baked again after L6, the lamps of the seat after L9. `tomcat_light` and `tomcat_cockpit` pass. New checks: no line of sight below the rails meets the world (`check_closed`), and the round glass faces the pilot (fails with the model of `main`).
- **L9** Looks with the final light at 11, 16 and 22 h. Fixed: a pale floor at night, because every part shows its lamps at full strength; `FAINT` in `cockpit_light.py` holds them back.
- **L10** Frame time at 1920 x 1080, median of two rounds: F-14A 13.5 and 13.8 ms, F-15E 12.7 ms (second round disturbed), F-16 10.2 and 11.8 ms. The former F-14A cockpit took 15.5 ms.
- **L11** Commits: 148103f (shared castings), 93be8c2 (light entries), de59e17 (F-14A, T1-T6).
- **L12** Whole suite: 265 of 265 pass in 10 min 45 s; `tomcat_cockpit` ran again with its last check. `review assess` of a704efc..de59e17: medium, no review due. Risk: none; the shared kits give the other jets the same models byte for byte.
