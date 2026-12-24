# Su-35 cockpit realism

Objective: make the Su-35 cockpit look close to a photograph, with the baked light the other crafted cockpits use and rebuilt models. Branch `feat/flanker-realism` from `main` (f55a09e).
Delivery: `ask-on-risk`; push and merge only when the user asks.
Tests: `python3 -u tests/run.py --memory 7 <names>`; whole suite under a 7 GB memory limit.

## Specs

- **S1** User: "Lets improve the visuals of the Su-35 cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost." Four pictures came with it: the panel from the seat and three views down at the consoles.
- **S2** User: "Make whatever change you need, 3d model, light, shadows, surfaces, etc."
- **S3** User: "Have a look at the Su-35 [four images] DCS manual for references if available or any other reference".
- **S4** User: "remember that the mirrors are folded in my pictures but I want them visible".
- **S5** (assumption) Shapes and colours follow those pictures and the photographs of real Su-35S cockpits the user gave on 2026-12-22: blue enamel worn at its edges, olive-grey display frames with black keys and white stars, olive-grey up-front panel, bolted blue bow with a channel, lamps on arms, blue air pipes with bronze nozzles, olive quilted seat with twin red handles, olive floor.
- **S6** (assumption) Light: skylight, bounced sunlight and lamps are baked; the sun casts live shadows.
- **S7** (assumption) Everything that worked keeps working: displays, up-front panel, side display, standby instrument, cautions, head-up display, clickable controls, start-up, lamps, night view, combat. The other cockpits keep their look; frame time stays close to that of the F/A-18F.
- **S8** Earlier corrections of the user on this cockpit stay: about the frame "It has mirrors and bolts"; three unfolded mirrors, "they shiukd be ike this more or less"; "can we move the view a bit up so that by default, the top rearview mirror is seen?"; "We can see through the cockpit there" (under the ears of the hood).
- **S9** (assumption) No direction below the rails of the canopy shows the world outside, from any position of the head.

## Tasks

- [x] T1 (S1, S3, S5) Look for references and measure them. Route: inline.
- [x] T2 (S1-S5) Front: hood, panels, displays, up-front panel, head-up display, pedestal. Route: inline. Commit: de24d70.
- [x] T3 (S1-S5, S8) Canopy: bow with its channel and nuts, mirrors, lamps, air pipes, sills, handles. Route: inline. Commit: de24d70.
- [x] T4 (S1-S5) Sides: consoles, side display, throttles, stick, walls; seat. Route: inline. Commit: de24d70.
- [x] T5 (S1, S6, S7) Station: materials, live faces, mirrors, lamps. Route: inline. Commit: de24d70.
- [x] T6 (S6) Bake the light. Route: inline. Commit: de24d70.
- [x] T7 (S7) Remove what only the old Su-35 cockpit used from the shared code. Route: inline. Commit: ab02e36.
- [x] T8 (S1-S9) Checks by eye at several hours, frame time, tests, documents, whole suite. Route: inline. Commit: 89bf128.

## Log

- **L1** (2026-12-24, verbatim) "Lets improve the visuals of the Su-35 cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost. Make whatever change you need, 3d model, light, shadows, surfaces, etc. Have a look at the Su-35 [four images] DCS manual for references if available or any other reference"
- **L2** (2026-12-24, verbatim) "remember that the mirrors are folded in my pictures but I want them visible"
- **L3** There is no DCS manual of the Su-35: no official module exists, only a community project. The user's pictures and two photographs of real cockpits are the references. Colours measured on them: bow lit 79a9b6, bow shade 1a3546; consoles lit 6d95a9, shade 1d4674; panel 2e5171; up-front panel 3a3933; floor 3b4f25; sensor boxes 515c4e.
- **L4** Route: inline for every task. The four models share coordinates and are built one after another, so there are no independent units for parallel writers.
- **L5** Gaps: the engine's ray test misses triangles smaller than about 1e-5 square metres, so the tests scale the cockpit by 1000 first. A real slot of 10 by 5 mm showed between the display and the ear of the hood from an offset head; a plate behind it closes it. RED in `flanker_cockpit` ("No slot beside the display"), then GREEN.
- **L6** The tone curve of the game takes the red out of dark colours, so blue enamel in shade looked black. `LIFT` in `cockpit_light.py` raises only the darkest places, for this jet alone.
- **L7** The Su-35 was the last cockpit under the engine's light. Shared leftovers removed: `lamplight`, `coatings`, `legends`, `viper_finish.gdshader`, `viper_ball.gdshader` and the Su-35 variant of `viper_seat.py`. Differential check: 4008 lines of material values for nine jets and the common cockpit, by day and by night, are the same before and after; the seats of the F-16 and MiG-29 come out byte for byte the same. The check caught one line of `_gyro()` that was still needed.
- **L8** The bakes of the consoles and the canopy ran out of their 4 GB after their skylight was saved; their lamps ran again on their own with 5.5 GB.
- **L9** Beside the pictures the consoles, the floor and the seat were too dark in shade (03182e against 1d4471), so `LIFT` now differs by part. The new values were applied to the finished skylight and bounce sheets of the front, sides and seat instead of rendering them again; a new bake gives the same but for the rounding of 8-bit images. Consoles in shade are now near 194165.
- **L10** Beside the pictures the bow was too blue in the sun (hue 197 against 190) and the consoles too saturated in shade, so the enamels moved a little to green and grey: bow 557b83, consoles 4b7084. Only colours changed in the models, so their light stays valid.
- **L11** RED in `flanker_light`: "Screen SMALL receives skylight: 0.007". The three console displays had the clear glass that the bake leaves out. They have an opaque dark face now and the consoles were baked again.
- **L12** Checks: `flanker_cockpit`, `flanker_light` and the cockpit and light tests of the seven other baked jets pass. Median frame at 1920x1080: 15.1 ms, and 15.3 ms in the F/A-18F.
- **L13** Independent check of the shared code (item 3): no regression. 49,546 values of materials, places and lights in ten other cockpits, over 23 changes of aircraft, equal those of f55a09e. It found that "Its lamps are baked" in `fulcrum_light` could not fail, because the lamps never ran at night in that test; now they do, seen RED with the lamps forced on.
- **L14** Whole suite: 268 of 268 tests pass (11 min 18 s, 7 GB). Pictures checked at 11, 17 and 22 h. Native review: medium, not due.
