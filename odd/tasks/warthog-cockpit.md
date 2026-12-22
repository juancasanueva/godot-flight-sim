# Warthog cockpit: a working A-10C with two MFCDs

Objective: replace the simple A-10 dashboard with a modelled, working A-10C cockpit at the level of the F-16's. Branch `feat/warthog-cockpit`, base `5378762`, delivery ask-on-risk (nothing is pushed without a request).
Tests: `godot --headless --path . -s tests/<name>.gd`. Heavy jobs run one at a time under a 7 GB memory cap.

## Specs

- S1. "now lets do the A-10C cockpit. It has to be incredible! like the F16..."
- S2. "we will do the A10C version that has two MFD. like these images" The panel follows the four pictures: two MFCDs outboard, threat scope, airspeed, attitude ball, course indicator, vertical speed and altimeter between them, twelve engine gauges and the fuel gauge on the right, landing gear and armament panels on the left, fire handles and striped brows on the glareshield, keypad under the HUD, centre stick, canopy bow with bolts.
- S3. "look for more material if you need it, and use blender" All fixed and moving parts are modelled by Blender scripts in `models/interior/`.
- S4. "You can reuse some stuff from the F16 I guess, like the MDFs, horizontal horizon, etc." Displays, ball, map, targeting camera, glass and lighting come from shared code, not from copies.
- S5. (assumption) MFCD pages suit the A-10, which has no radar: TAD moving map, DSMS stores with the real loadout of the 11 stations, TGP targeting camera, STAT systems, PFD flight display. The buttons under the glass go straight to a page; `-` and `=` keep turning them.
- S6. (assumption) The instruments work: twin engine gauges, APU, fuel, hydraulics, flaps, gear lights, clock, standby horizon and compass, accelerometer, angle of attack, course indicator, caution panel, master caution, fire handles, stick and both throttles.
- S7. (assumption) The start-up (`Shift+6`) and clicks at any time work with the cockpit's own switches, as in the F-16; `J` leans in.
- S8. (assumption) The canopy mirrors work, night lighting and night vision work, and nothing shakes or flickers far from the origin.
- S9. (assumption) The F-16C, the Barak II and the other 12 cockpits keep their look and behaviour. Engine and fuel readings are indications only.

## Tasks

- [x] T1. Shared cockpit base and Blender kits, F-16 unchanged (S4, S9) — inline, 695be99
- [x] T2. Blender: front panel, glareshield, keypad, HUD frame, windscreen posts and canopy bow (S1, S2, S3) — inline, 8f94158
- [x] T3. Blender: consoles, caution panel, centre stick, twin throttles, seat (S2, S3) — inline, 8f94158
- [x] T4. Twin-engine systems and lamps (S6, S9) — inline, 3dedc69
- [x] T5. Gauges, balls, lamps and HUD symbols (S2, S6) — inline, 645915d
- [x] T6. MFCD pages (S4, S5) — inline, 645915d
- [x] T7. Switches, start-up, lean in, mirrors, night lighting (S7, S8) — inline, 1022cdd, 645915d
- [x] T8. Documentation, visual checks in day and night, full suite (S1, S9) — inline

## Log

- L1 (2026-12-22, user, verbatim): "now lets do the A-10C cockpit. It has to be incredible! like the F16... we will do the A10C version that has two MFD. like these images: [4 images] look for more material if you need it, and use blender. You can reuse some stuff from the F16 I guess, like the MDFs, horizontal horizon, etc."
- L2 (2026-12-22): Sources read: the four pictures, a public list of the cockpit's controls and a public flight manual (layout of consoles, caution panel legends, HUD and stores page). Only layout and names were taken; every model, texture and symbol is drawn here.
- L3 (2026-12-22): Routes are inline: the parts depend on one another and share the coordinates of the panel.
- L4 (2026-12-22): Checks: `warthog_cockpit`, `warthog_systems`, `cockpit_kit`, `cockpit_systems` and the F-16 tests pass; the F-16 GLBs are byte-identical after the kits changed. Rendered at noon, dawn, night, start-up, with an engine fire and over the carrier; frame cost equals the F-16's (16 ms on the integrated GPU). The first pass was too blue: the kits gained `recolor()` for the jet's brownish greys.
- 2026-12-22, user: "I pull on the stick and the plane does not go up, and siddently, it jumps up a lot, immediately." and "try to reproduce it". Reproduced in every aircraft: the runway code ignored the stick below 76 m/s, then set 9.7 degrees of pitch and 13 m/s of climb in one frame. Now the nose rotates about the main wheels, and climb, control and thrust build up over 1.5 s. RED/GREEN in `tests/takeoff.gd`; 20 flight, airport, carrier and cockpit tests pass. The catapult launch still sets its pitch in one frame (not requested).
- 2026-12-22: full suite on `f56cc7b`: 250 scripts, all exit 0 with no errors. `flyby` and `performance` are not part of the headless suite and were not run. User on the take-off: "perfect".
