# F-15E cockpit realism

Objective: make the F-15E cockpit look close to a photograph, with the baked light of the MiG-29, F-16 and A-10 and rebuilt models. Branch `feat/strike-realism` from `main` (285cd93).
Delivery: `ask-on-risk`; push and merge only when the user asks.
Tests: `python3 -u tests/run.py --memory 7 <names>`; whole suite under a 7 GB memory limit.

## Specs

- **S1** User: "Lets improve the visuals of the F15E cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost." The six screenshots show the DCS F-15E front seat: the default view with the whole canopy bow, the panel from the left seat edge, the panel in sunlight, the panel straight on, the head-up display, and a banked view with both horizons.
- **S2** User: "Make whatever change you need, 3d model, light, shadows, surfaces, etc."
- **S3** User: "Have a look at the F15E [...] DCS manuals for references."
- **S4** (assumption) Shapes and colours follow the screenshots: blue grey enamel with chipped edges and rivets, dark units with pale lettering, deep up-front controller with maroon lines, black bow with bolts, three rounded mirrors, compass box, cables, grab handles and shoot lights, wide glass in black arms, yellow and black handles, worn grey floor plates.
- **S5** (assumption) Light: skylight, bounced sunlight and lamps are baked; the sun casts live shadows; the speed blur leaves the panel alone.
- **S6** (assumption) Everything that worked keeps working: three displays and their keys, up-front controller, engine display, gauges, clickable controls, start-up, lamps, night view, mirrors, combat. The F-15EX, which shares code with it, and the other cockpits keep their look; frame time stays close to that of the F-16.
- **S7** User, with a screenshot of the rear end of the right wall: "we can see through". No direction below the rails of the canopy shows the world outside, from any position of the head.

## Tasks

- [x] T1 (S1, S3, S4) Measure the screenshots: camera of each, places and depths of the parts. Route: inline.
- [x] T2 (S1-S4) Front: panel, hood, displays, up-front controller, gauges, pedestal, head-up display. Route: inline.
- [x] T3 (S1-S4) Canopy: bow, mirrors, compass, lights, cables, sills. Route: inline.
- [x] T4 (S1-S4) Sides: consoles, throttles, stick, walls; seat. Route: inline.
- [x] T5 (S1, S5, S6) Station: materials, live faces, pages, ball, symbols on the combiner. Route: inline.
- [x] T6 (S5) Bake the light. Route: inline.
- [x] T7 (S1-S6) Checks by eye at several hours, frame time, tests, documents, whole suite. Route: inline.
- [x] T8 (S7) Close the gaps behind the seat line, with a test. Route: inline.

## Log

- **L1** (2026-12-23) User request, verbatim: "Lets improve the visuals of the F15E cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost. Make whatever change you need, 3d model, light, shadows, surfaces, etc. Have a look at the F15E [six images] DCS manuals for references." Images: dcs-f-15e-takeoff, dcs-razbam-f-15e-road-to-release-02, F15Black, maxresdefault (two), razbam-f-15e-wip-cockpit-may12.
- **L2** Route of T1-T5: inline, no writer reason. Models rebuilt from the screenshots: `strike_front.py`, `strike_canopy.py`, `strike_sides.py` and a new `strike_seat.py`. `crafted_station.gd` accepts a jet without baked models, so that `f15.gd` serves both F-15s. `eagle_canopy.py` and the F-15EX seat were split from the scripts that built both jets; the GLBs of the other jets came out byte for byte the same.
- **L3** Looks at 11 h against the screenshots. Fixed: squashed symbols (upright plane), gaps and flaps at the foot of the bow, blank compass, enamel too light and blue, mint green tubes (`phosphor_tint`), coarse pink braid, dull handles, a lamp behind a bracket, facets on the canopy handle.
- **L4** The floor plates were black: the hull of `cockpit_light.py` lay in their plane. It now ends at -1.2 m. The sheets of the other jets were not baked again.
- **L5** `strike_cockpit` and `eagle_cockpit` pass. Final bake: 40 samples at 2048 pixels.
- **L6** Looks with the final light at 11, 19 and 22 h, in combat, after a hit, on approach and at start-up. Fixed: warning lights that the sun lit while they were off, a compass card that carried its baked shadow round, facets on the canopy handle (canopy baked again).
- **L7** Frame time at 1920 x 1080: F-15E 13.3 ms, A-10 13.4 ms, F-16 10.8 ms (median).
- **L8** Whole suite: 264 of 264 pass; the F-15E tests ran again after the last change to the lights. The F-15EX, F/A-18F, F-14A, Su-35, MiG-29, F-16 and A-10 look the same as on `main` in two views each, within the noise of the renderer.
- **L9** Commits: 17b136d (shared station and kits), d2ebdd2 (F-15E, T1-T6), cae4b15 (mirror parameters that nothing uses). `review assess`: medium, no review due. Risk: none; the shared station keeps its behaviour and tests cover both F-15s.
- **L10** (2026-12-23) User, while flying, with a circled screenshot: "we can see through". The walls of `strike_sides.py` ended 9 cm ahead of the bulkhead of `strike_seat.py`, on both sides. Walls, ledges and trays now reach it, the lock tube ends in a socket, and the corners of the bulkhead no longer show above the rails. New check `check_closed` in `strike_cockpit.gd` casts 6384 lines of sight from three head positions: 34 met nothing with the old model, none with the new one. Light of the sides and the seat baked again. Looks from both sides at 11 h show closed walls; `strike_cockpit`, `strike_light`, `strike` and `strike_systems` pass. The same scan finds a sliver beside the seat of the A-10, on both sides (131 degrees to the side, 40 down); not changed here. Risk: none.
- **L11** (2026-12-23) User approved closing the sliver of the A-10 ("yes"): own commit, see `warthog-realism.md`. `check_closed` now lives in `cockpit_systems.gd`.
