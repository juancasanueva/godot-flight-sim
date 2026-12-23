# MiG-29 cockpit realism

Objective: make the modelled MiG-29 cockpit look close to a photograph, at a cost an integrated graphics card can carry. Branch `feat/fulcrum-realism` from `main` (6ef467a).
Delivery: `ask-on-risk`; push and merge only when the user asks.
Tests: `python3 -u tests/run.py --memory 7 <names>`; whole suite under a 7 GB memory limit.

## Specs

- **S1** User: "Lets improve the visuals of the Mig-29 cockpit. I want it to look very very realistic, like the screenshot, it has to look like a AAA game, like a real photograph almost." The screenshot is a DCS MiG-29 at sunset.
- **S2** (assumption) Light: skylight and sunlight bounce around the cockpit as they would, follow the hour, the weather and the attitude of the jet; the canopy frame, mirrors, sight and hood cast sun shadows that move over the panel.
- **S3** (assumption) Surfaces: paint, crackle black, rubber, leather, fabric, bare metal and glass each have their own relief, gloss, dirt in corners and worn edges.
- **S4** (assumption) Shapes: thick bow with its steps, padded walls, sight frame, hood, compass, knobs and dials with the depth of the screenshot. Mirrors stay unfolded, as asked before.
- **S5** (assumption) Dials and legends: sharp, warm lit at dusk and night as in the screenshot.
- **S6** (assumption) Frame time stays close to today's; every other cockpit keeps its look.

## Tasks

- [x] T1 (S2) Second UV set and light baker in Blender. Route: inline.
- [x] T2 (S2, S3, S6) Cockpit shader, sky probe, sun shadow map. Route: inline.
- [x] T3 (S3) Surface maps: relief, gloss, wear. Route: inline.
- [x] T4 (S4, S5) Geometry and dials against the screenshot. Route: inline.
- [x] T5 (S1-S6) Checks by eye at several hours, frame time, tests, documents, whole suite. Route: inline.

## Log

- **L1** (2026-12-23) User request, verbatim: "Lets improve the visuals of the Mig-29 cockpit. I want it to look very very realistic, like the screenshot, it has to look like a AAA game, like a real photograph almost." [Image: Screen_240620_001745.jpg]
- Before: no part of the cockpit casts a shadow in it, ambient light is one constant, one grey texture serves all paints. 245,000 triangles. Graphics card: integrated Radeon 860M, so light is baked and the shader stays small.
- T1: `light_map.py` lays every surface on one 2048 sheet per part, `cockpit_light.py` renders the light of five sides of the sky, what surfaces pass on, the lamps and the edges with Cycles on the processor (1.6 GB, about six minutes per part at 40 samples).
- T2: `craft.gd` measures the sky of the game on the same five sides and draws the shadows of the sun from `fulcrum_shade.glb` (113,220 triangles, 1536 sheet, only when the sun moves in the cockpit). Rejected: more lights of the engine (one shadow map per light, no bounced light) and SDFGI (too slow on this card, too coarse for a cockpit).
- T3: `surface_maps.py` packs CC0 scans of ambientCG into two files.
- T4: stepped bow with pink sealant, turned dials under glass, leather pad, bolted sight, thicker mirror frames. Words became cards that show a printed sheet: letters of a few pixels broke up as polygons.
- Checked by eye at noon, golden hour, sunset and night.
- Frame time at 1920x1080 without a limit, same run, median: Su-35 11.3 ms, MiG-29 13.0 ms (0.8 ms of it on the graphics card). An earlier reading of no difference was taken on a busy machine. Sharing one material per paint and skipping the fine samples in full shadow did not change it measurably.
- Shared kits: Su-35, F-14A, F/A-18F, A-10C and F-16 models rebuild byte for byte. `strike_front.glb` differs by 20 bytes from the stored one with the old kit too; stored file kept.
- RED: `cockpit_systems` failed on the viewports of `craft.gd` ("Trying to assign value of type 'SubViewport'"); the test and `steady.gd` now leave out parts that another camera draws. New test `fulcrum_light`.
- Seen up close with the final light and fixed: teeth along the shadow edges (the filter was finer than the sheet; it now follows the slope of the surface and stays wider than a pixel) and four holes of the padded box half buried in its curve. Only those discs moved, so the baked sheets stay valid.
- Commits: ce72ad5 (T1, T3), d9a330b (T2, T4, T5). Review assessment from 6ef467a: medium, not due (under_budget).
- Whole suite: 260 of 261 passed beside the bake under 4.5 GB; `rig` needs 4.6 GB and passed alone under 7 GB. After the last fixes the 14 cockpit tests passed again.
- 2026-12-24, found by the scan made for the A-10C and approved by the user, branch `fix/fulcrum-sill`: daylight in a slit about 30 cm long below the rubber edge of the left hood, whose panel ended under the rubber and not behind it; and a small wedge below the inner corner of the right hood, closed with a cheek. `check_deck` in `tests/fulcrum_cockpit.gd` looks just below both edges from three places of the head and failed at both with the old model; `check_closed` now runs for this cockpit too. Light of the front baked again.
