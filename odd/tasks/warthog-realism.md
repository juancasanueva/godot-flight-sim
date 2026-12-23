# A-10C cockpit realism

Objective: make the A-10C cockpit look close to a photograph, with the baked light of the F-16 and rebuilt models. Branch `feat/warthog-realism` from `main` (56a439e).
Delivery: `ask-on-risk`; push and merge only when the user asks.
Tests: `python3 -u tests/run.py --memory 7 <names>`; whole suite under a 7 GB memory limit.

## Specs

- **S1** User: "Lets improve the visuals of the A10 cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost." The screenshots show the DCS A-10C II: the panel in hard sunlight from the left seat edge, the left console and throttle from close by, and the default view with the head-up display.
- **S2** User: "Make whatever change you need, 3d model, light, shadows, surfaces, etc."
- **S3** User: "Have a look at the A10 DCS manuals for references."
- **S4** User: "also, I am not sure the shape of the circular frame is correct on our current a10 cockpit". It is not: ours has upright sides and a round top; the real bow narrows from the sills to the crown in one curve, stands upright 54 cm before the pilot, and carries three mirrors set into its band.
- **S5** (assumption) Shapes and colours follow the screenshots: dark brown grey panels with chipped edges, light grey sheet behind them, dark bow with domed bolts, yellow canopy handles, blue grey keys, white bat switches, console panels held by quarter-turn screws, ribbed throttle grips, yellow ejection handles.
- **S6** (assumption) Light: skylight, bounced sunlight and lamps are baked; the sun casts live shadows; the speed blur leaves the panel alone.
- **S7** (assumption) Everything that worked keeps working: displays, clickable controls, start-up, lamps, night view, mirrors, sight ring, gauges. Other cockpits keep their look; frame time stays close to that of the F-16.

## Tasks

- [x] T1 (S5, S7) Tools shared with the F-16 scripts, its models unchanged; one station for the cockpits with baked light. Route: inline. Commits 89740dc, bfe049d, c19804c.
- [x] T2 (S1-S5) Front: panel, brows, keypad, displays, gauges, pedestal, head-up display. Route: inline. Commit 41914f5.
- [x] T3 (S1-S5) Canopy: bow, mirrors, windscreen posts, sills, handles. Route: inline. Commit 41914f5.
- [x] T4 (S1-S5) Sides: consoles, throttles, stick, brake and camera boxes; seat. Route: inline. Commit 41914f5.
- [x] T5 (S1, S6, S7) Station: materials, live faces, balls, symbols on the combiner. Route: inline. Commit 41914f5.
- [x] T6 (S6) Bake the light. Route: inline. Commit 41914f5.
- [x] T7 (S1-S7) Checks by eye at several hours, frame time, tests, documents, whole suite. Route: inline. Commit 41914f5.

## Log

- **L1** (2026-12-23) User request, verbatim: "Lets improve the visuals of the A10 cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost. Make whatever change you need, 3d model, light, shadows, surfaces, etc. Have a look at the A10 DCS manuals for references." [Images: a0f684bd...jpg, factory-new.png, maxresdefault.jpg]
- **L2** (2026-12-23) User, during the work: "also, I am not sure the shape of the circular frame is correct on our current a10 cockpit"
- References: the DCS A-10C II Flight Manual, pages 105-206, and Chuck's A-10C guide, pages 13-70, for the names and places of the controls. All geometry, prints and pictures here are drawn anew.
- Measured: the wide front view of Chuck's guide (page 14) fits a lens of 831.5 pixels that looks 8.4 degrees down at an upright panel. With 21 points of the panel, the first screenshot of the user was placed too (1.8 pixels rms), so parts seen in both have a depth: bow 544 mm, brows 640 to 670 mm, canopy handle 491 mm.
- Shape of the bow: the new one follows the outline of the first screenshot, with the mirrors inside the band; a check ties the panes of the mirrors to the model.
- Found on the way: a plate in front of both displays hid their pictures (`check_clear` in `tests/warthog_cockpit.gd` now looks along the pilot's line of sight), and the bake skips clear materials, which left the caution lights black by day (`check_baked_windows` in `tests/warthog_light.gd`).
- Whole suite on 2026-12-23: 263 of 263 passed in 21 min 59 s, with the final models and a coarse bake. The caution lights and the console sheets changed after it; the cockpit tests ran again.
- Frame time at 1920x1080 in the same place: 12.6 to 12.8 ms with the A-10, 12.5 to 12.6 ms with the F-16, 11.1 ms without a cockpit.
- Looks at 11:00, 12:00, 17:36, 19:24 and 23:00, in a fight, damaged, on approach and during start-up; every start-up switch can be seen from the seat.
- After the last bake of the consoles: the 64 tests that touch a cockpit or an aircraft passed in 3 min 24 s.
- Shared code: the F-16, MiG-29 and F/A-18F cockpits were photographed on `main` and on this branch from three angles; the pictures differ only by edge shimmer and by the settling of the exposure.
- Review assessment of the branch: medium, `under_budget`, no review due.
- 2026-12-23, found by the scan for the F-15E and approved by the user: a sliver of the outside beside the seat, on both sides, because the bulkhead was narrower than the quilted walls. The bulkhead of `warthog_seat.py` now runs behind them; light of the seat baked again. `check_closed` moved to `cockpit_systems.gd` and runs for both jets: 28 of 6384 lines of sight met nothing with the old seat, none with the new one. 13 cockpit tests pass.
- 2026-12-23, reported by the user in the game, branch `fix/warthog-hood`:
  - "What are those things stiking out?": two dark corners above the hood. They were the ends of the sheet that keeps the sky out of the nose, 1.08 m ahead; it now drops at both ends. `check_hood` in `tests/warthog_cockpit.gd` looks beside the hood on both sides and failed in six directions before.
  - "we can see through the cockpit here": a gap between the engine gauges and the air louvers. The black plate behind the panel stopped short there and is now as wide as the panel. `check_closed` in `tests/cockpit_systems.gd` also looks ahead under the panel now, in every cockpit that calls it, and counts only the sheets that face the pilot; it failed at that place before.
  - "I want the defualt view to look a bit up [...] so we can see the top mirror": the seat view looks 0.09 rad down (0.147 before), and a check keeps the whole mirror of the crown in it.
  - The light of the front and of the canopy was baked again. A front part needs more than 3.7 GB of memory: with less the bake is killed half way, and old sheets on a new shape show as dark patches.
