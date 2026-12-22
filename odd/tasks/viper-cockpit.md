# Viper cockpit: live F-16 instruments and displays

Objective: turn the F-16C / Barak II cockpit from mostly painted dials into a working one, with rich display pages. Branch `feat/viper-cockpit`, base `6b16dac`, delivery ask-on-risk (nothing is pushed without a request).
Tests: `godot --headless --path . -s tests/<name>.gd`. Heavy jobs run one at a time under a 7 GB memory cap.

## Specs

- S1. "now lets improve the F16 cockpit. Make it stunning!"
- S2. "make the MDFs show nice info" (assumption) Both multifunction displays get their own sharp screens and a set of pages, each fed by live flight data: FCR radar, HSD moving map, SMS stores, ENG engine and damage, PFD flight display and TGP targeting camera. `-` changes the left page and `=` the right one; Shift goes back.
- S3. "make the horizon on the top right work" The standby horizon to the right of the keypad is paint on the mesh. It must follow pitch and roll, like the main attitude indicator.
- S4. "etc..." (assumption) The other painted instruments work too: threat scope, fuel flow, oil, nozzle, RPM, FTIT, fuel, clock, angle of attack and vertical speed tapes, angle of attack indexer, warning lights, stick and throttle.
- S5. "surprise me!" (assumption) The targeting camera shows a real second view of the world, follows the locked target and rides the player's missile until it hits. `J` leans in to read the panel. The displays run a self-test at power up and break up when the jet is hit.
- S6. (assumption) The other 13 cockpits, the shared radar and map atlas, and the five cities keep their behaviour. The Barak II shares everything with the F-16C.
- S7. (assumption) Fuel and engine readings are indications only: running low does not change the flight.
- S8. (assumption) The new screens may not make a frame noticeably slower; the camera only renders while its page is shown.
- S9. "I want the view to stay where i put it and to go back to the default view i can still press J twice." In the cockpit, the view set with the hat or the right mouse button stays after the release. In the other jets, which have no panel view, one press of `J` recenters. The chase view keeps recentering by itself. Mouse Aim keeps steering while its circle is out of view.
- S10. "When we press shift 6 to get to the start up sequence, we get some ugly buttons in front of us. Cant we do this with the buttons we have in the cockpit?" The F-16C and Barak II start with their own console switches, and `Shift+I` works their own controls too. The other jets keep the rail. (assumption) The head turns to each switch by itself; the numbers 1-8 keep working.
- S11. "when those buttons are shown the camera shakes a bit. why?" The view must hold still during the start-up.
- S12. "why do we need to press shift-I to be able to click on the buttons? cant we click anytime we want?" In the F-16C and Barak II a click on a control or display works at any time in flight; other clicks still fire. If the mouse steers, leaning in with `J` frees it.
- S13. "when we are rolling on the runway with full afterburned, the aircraft shakes a lot... I dont think its realistic... make it shake less" In every view a runway roll gives only a faint tremor. Catapult shots, arrested landings, gusts and the gamepad rumble stay as they were.
- S14. "also, when we fly, the aircraft shakes a bit and the displays and knobs flikker" In flight the panel, its displays and its knobs hold still and do not flicker, anywhere on the map and in every aircraft. Gusts, hits and gun recoil still shake the view.
- S15. "when we are flying in full afterburner in the cockpit, maybe i should shake a little..." In flight the afterburner shakes the cockpit view a little, in every aircraft that has one, with a short kick as it lights. Dry thrust stays smooth and the runway roll stays gentle.

## Tasks

- [x] T1. Systems model: engine, fuel, angle of attack, load and warnings (S4, S6, S7) — inline — 19c227e, 219c634
- [x] T2. Blender: remove painted needles and horizon, one material per lamp, separate stick and throttle (S3, S4) — inline — 97ad18b
- [x] T3. Live instruments: attitude balls, dials, threat scope, lamps, controls (S3, S4) — inline — 219c634
- [x] T4. Display pages, page keys, lean in, display glass (S1, S2, S5) — inline — b3a7d90, 219c634
- [x] T5. Targeting camera and missile view (S5, S8) — inline — b3a7d90, 219c634
- [x] T6. HUD glass, night lighting, documentation, full suite (S1, S6) — inline — 219c634, 44caa83
- [x] T7. Cockpit view stays where it is left; `J` recenters (S9) — inline — 219c634
- [x] T8. Start-up and panel mode with the real switches, steady view (S10, S11) — inline — 97ad18b, 219c634
- [x] T9. Click the controls at any time in flight (S12) — inline — 219c634
- [x] T10. Gentle runway roll (S13) — inline — fe8f4f4, 219c634
- [x] T11. Cockpit drawn relative to the eye (S14) — inline — 9e22d44, 219c634
- [x] T12. Afterburner rumble in the cockpit (S15) — inline — fe8f4f4, 219c634

## Log

- L1 (2026-12-22, user, verbatim): "now lets improve the F16 cockpit. Make it stunning! make the MDFs show nice info, make the horizon on the top right work, etc... surprise me!"
- L2 (2026-12-22): The horizon beside the keypad is the `Standby earth` / `Standby sky` disc in `models/interior/viper_front.py`; nothing drives it. Threat scope, fuel flow, engine dials, tapes, warning lights, stick and throttle are static too. The displays are 134-pixel crops of the atlas shared with the other jets.
- L3 (2026-12-22, user, verbatim): "When I am inside the cockpit and I move the view with the cooliehat of the joystick or the right mouse button, once I release it it does back to the default view. I want the view to stay where i put it and to go back to the default view i can still press J twice."
- L4 (2026-12-22, user, verbatim): "perfect. Now one last thing. When we press shift 6 to get to the start up sequence, we get some ugly buttons in front of us. Cant we do this with the buttons we have in the cockpit?"
- L5 (2026-12-22, user, verbatim): "also, when those buttons are shown the camera shakes a bit. why?" Cause: the idle sway of the pilot's eye (2.5 mm) at SFO, 25 km from the origin, where 32-bit positions move in steps of 2 mm. The sway now stops over the switches and fades out far from the origin.
- L6 (2026-12-22, user, verbatim): "why do we need to press shift-I to be able to click on the buttons? cant we click anytime we want?"
- L7 (2026-12-22, user, verbatim): "when we are rolling on the runway with full afterburned, the aircraft shakes a lot... I dont think its realistic... make it shake less" Measured: the eye moved up to 12 mm at 7-9 Hz, almost a degree of the panel; now about 0.05 degrees.
- L8 (2026-12-22, user, verbatim): "also, when we fly, the aircraft shakes a bit and the displays and knobs flikker" Cause: far from the origin the graphics card adds and removes the aircraft's position in steps of up to 2 mm, differently for each part and frame. Every part now gets the eye in its own space. Mean change of the panel between two frames at SFO: 10.7 before, 0.005 after; other jets 0.001 to 0.047.
- L9 (2026-12-22): Once the glass held still, the scuffs of the canopy showed as a regular grid of dots. They are now a few hairline arcs and faint dust that glint near the sun.
- L10 (2026-12-22, user, verbatim): "when we are flying in full afterburner in the cockpit, maybe i should shake a little..."
- L11 (2026-12-22): Full suite, one test at a time: 246 of 247 passed; `aircraft_live` expected only meshes under a cockpit and now compares the geometry alone (passes). `flyby` and `performance` are not part of the suite run. Flicker was measured on rendered frames; the user flew it and approved the shake.
