# F-15EX cockpit realism

Objective: make the F-15EX cockpit look close to a photograph, with the baked light of the F-15E, F-14A, A-10, F-16 and MiG-29 and rebuilt models. Branch `feat/eagle-realism` from `main` (9dee9a0).
Delivery: `ask-on-risk`; push and merge only when the user asks.
Tests: `python3 -u tests/run.py --memory 7 <names>`; whole suite under a 7 GB memory limit.

## Specs

- **S1** User: "Lets improve the visuals of the F15EX cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost." The three images show one Boeing photograph of the front seat at dusk: the whole cockpit, and two wide crops of it.
- **S2** User: "Make whatever change you need, 3d model, light, shadows, surfaces, etc."
- **S3** User: "Have a look at the F15EX DCS manual for references if available or any other reference".
- **S4** (assumption) Shapes and colours follow the photograph: charcoal metal with worn bright edges and rows of small bolts, deep shadow under a thin hood, one bright large display between ten lilac keys a side, dark units with crisp white lettering, bronze throttle scale, green oxygen hose, yellow and black handles.
- **S5** (assumption) Light: skylight, bounced sunlight and lamps are baked; the sun casts live shadows.
- **S6** (assumption) Everything that worked keeps working: the large display with its windows, strip and touch, keypad line, engine and standby displays, clickable controls, start-up, lamps, night view, combat. The F-15E, which shares code with it, and the other cockpits keep their look; frame time stays close to that of the F-15E.
- **S8** User, with two in-flight pictures of the closed canopy: "this shown the frame, which is not like the one we have now" and "also here". The frame has two rings: the dark arch of the windscreen with a row of hexagon bolts, and around it the canopy's own bow with three mirrors, two square lights, the compass in its box and the latches.
- **S7** (assumption) No direction below the rails of the canopy shows the world outside, from any position of the head.

## Tasks

- [x] T1 (S1, S3, S4) Measure the photograph and look for other references. Route: inline.
- [x] T2 (S1-S4) Front: panel, hood, display, keypad unit, side units, pedestal, head-up display. Route: inline.
- [x] T3 (S1-S4, S8) Canopy: arch of the windscreen, bow with its mirrors, lights and compass, sills, handles. Route: inline.
- [x] T4 (S1-S4) Sides: consoles, throttles, stick, walls; seat. Route: inline.
- [x] T5 (S1, S5, S6) Station: materials, live faces, pages, symbols on the combiner. Route: inline.
- [x] T6 (S5) Bake the light. Route: inline.
- [x] T7 (S1-S7) Checks by eye at several hours, frame time, tests, documents, whole suite. Route: inline.

## Log

- **L1** (2026-12-24) User request, verbatim: "Lets improve the visuals of the F15EX cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost. Make whatever change you need, 3d model, light, shadows, surfaces, etc. Have a look at the F15EX DCS manual for references if available or any other reference [three images]". Images: Advanced-cockpit-4022573097, Boeing-F-15EX-Eagle-II-Inside-2893283553, Why-the-Boeing-F-15EX-Eagle-II-is-a-Game-Changer-130912622.
- **L2** There is no official DCS manual of the F-15EX, only community mods. Boeing's pilot in an article of The War Zone about the F-15QA: a 10x19-inch display, "an eight window display, a five window display" and "two giant 9x9 windows", a head-up display "a little narrower than the previous HUD", and a keypad "underneath the new low-profile Head-Up Display". The public manual of the DCS F-15E covers the consoles both jets share.
- **L3** (2026-12-24) User, mid-work, with two pictures of an F-15EX in flight, verbatim: "this shown the frame, which is not like the one we have now" and "also here". The Boeing photograph shows the canopy open, so only the arch of the windscreen is in it. S8 replaces the earlier rule to keep the plain bow.
- **L4** (2026-12-24) Shared parts moved to `f15_canopy.py` and `f15_desks.py`; the F-15E models came out byte for byte as before the move. The old `f15_front.py`, `f15_trays.py`, the `eagle` seat of `viper_seat.py` and the "plain station" path of `crafted_station.gd` served only the old F-15EX and are gone; the other seats of `viper_seat.py` build as before.
- **L5** (2026-12-24) A scan of closed parts with negative volume found pieces that were inside out: the ejection handles, the head of the stick and the pedals of both F-15s, a hose fitting and an anchor plate of the F-15E, the bead of the F-15EX glareshield. Their far inner side showed, mostly black. Turned, and the light of the F-15E front, sides and seat baked again.
- **L6** (2026-12-24) `tests/eagle_light.gd` found the text window of the keypad behind its casing: the line never showed. Moved forward.
- **L7** (2026-12-24) Cushion: folds steeper than the limit of a chart broke the light map into islands that looked like tears. `DRAPED` in `light_map.py` keeps folded cloth in one chart.
- **L8** (2026-12-24) Final light at 40 samples and 2048 pixels for the four parts. Looks at 7:30, 11, 16, 17, 19, 20 and 22 h, in a dogfight, on approach and during the start-up. Finger marks spread the morning sun over the large display and hid its text: `smears` of `crafted_dial.gdshader` is .25 there.
- **L9** Frame time at 1920 x 1080 on a busy machine, two rounds: F-15E 16.9 and 16.2 ms, F-15EX 18.2 and 16.4 ms (median).
- **L10** Whole suite: 266 of 266 tests passed in 10 min 17 s. Commits: e8ee719, cbb4783 (shared parts), 96100b1 (F-15E parts turned), d61d1ec (light map), 263b2b9 (finger marks), then the F-15EX and the clean-up. Risk: none for the F-15EX; shared code was checked by byte-identical models and the light tests of every baked cockpit. Review assessment from 9dee9a0: medium, `under_budget`, not due.
