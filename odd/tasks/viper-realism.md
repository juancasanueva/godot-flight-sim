# F-16 cockpit realism

Objective: make the F-16C cockpit look close to a photograph, with the baked light of the MiG-29 and rebuilt models. Branch `feat/viper-realism` from `main` (d929a95).
Delivery: `ask-on-risk`; push and merge only when the user asks.
Tests: `python3 -u tests/run.py --memory 7 <names>`; whole suite under a 7 GB memory limit.

## Specs

- **S1** User: "Lets improve the visuals of the F16 cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost." The screenshots show the DCS F-16C block 50: the whole panel from the front, the same in hard sunlight from the upper right, and the default view with the head-up display.
- **S2** User: "Make whatever change you need, 3d model, light, shadows, surfaces, etc."
- **S3** User: "Have a look at the F16 DCS manuals for references."
- **S4** (assumption) Shapes and colours follow the screenshots: light grey structure, black worn instrument boxes, brown black glareshield with chipped edges, wide head-up display posts, keypad with round and square keys, instruments under a deep brow, side consoles, bolted sills, bent grab bars, black sheepskin seat.
- **S5** (assumption) Light: skylight, bounced sunlight and lamps are baked; the sun casts live shadows.
- **S6** (assumption) Everything that worked keeps working: displays, clickable controls, start-up, lamps, night view, sight ring. The Barak II shares the cockpit. Other cockpits keep their look; frame time stays close to that of the MiG-29.

## Tasks

- [x] T1 (S1-S4) Front: glareshield, keypad, displays, pedestal, instruments, head-up display. Route: inline. Commit: 6f511cb.
- [x] T2 (S1-S4) Sides: auxiliary and side consoles, stick, throttle; sills, bolts, seal, grab bars; seat. Route: inline. Commit: 6f511cb.
- [x] T3 (S5) Light baker for more than one aircraft; bake the F-16. Route: inline. Commit: 8bde5e0, 6f511cb.
- [x] T4 (S1, S5, S6) Station: materials, faces of the instruments, symbols on the combiner. Route: inline. Commit: 6f511cb.
- [x] T5 (S1-S6) Checks by eye at several hours, frame time, tests, documents, whole suite. Route: inline. Commit: 6f511cb.

## Log

- **L1** (2026-12-23) User request, verbatim: "Lets improve the visuals of the F16 cockpit. I want it to look very very realistic, like the screenshots, it has to look like a AAA game, like a real photograph almost. Make whatever change you need, 3d model, light, shadows, surfaces, etc. Have a look at the F16 DCS manuals for references." [Images: A-A_FCR__and__HSD.jpg, dcs_f-16c_cockpit_02.jpg, dcs_f-16c_cockpit_03.jpg]
- References: the DCS F-16C Early Access Guide, pages 43-78, and Chuck's F-16C guide, pages 8-75, for the names and places of the controls. All geometry, prints and pictures here are drawn anew.
- Measured on the screenshots with a camera model (first one: 28.5 degrees down, 1380 pixels to the lens; the default view: 14.7 degrees; the front view of the guide: 24.5 degrees). The panel leans back about 20 degrees; the lip of the glareshield stands 119 mm and the keypad 100 mm before it.
- T1, T2: `viper_front.py`, `viper_sides.py`, `viper_canopy.py` (new) and the seat are built with the light sheet of the MiG-29 (`lit=True`). `front_craft.py` holds the parts that both front scripts use, and `fulcrum_front.glb` stayed the same byte for byte. So did the seats of the seven other jets. `fleece_map.py` draws the sheepskin.
- T4: `falcon_faces.gd`, `falcon_page.gd`, `falcon_pages/` and `crafted_ball.gdshader` belong to the F-16 alone. The ball drawing moved to `ball.gdshaderinc`; its text is unchanged for the other jets.
- Black paints need a reflectance of .05 to .08 here: the tone curve of the game crushes real ones.
- Lettering near the edge of the screen was smeared by the speed blur of the lens (`sky/immersion/lens.gdshader`), which covers the whole picture. `sharp` in `station.gd` turns it off in this cockpit; the others keep it.
- Sunlight leaked through the joint of wall and deck, as walls are one sheet thin and the shadow needs some distance: the canopy script now adds the skin of the fuselage outside them.
- The lens of the head-up display stuck 2 cm out of the keypad and showed as a dark corner on two keys; it is smaller and further forward now.
- `TURNED` in `cockpit_light.py` bakes the gear handle in its raised place, where it spends the flight.
- Looked at from noon to night, in flight, in a fight, damaged, on approach and through the start-up; compared with the three pictures of the user.
- T3: final light at 40 samples and 2048 pixels for the four parts.
- T5: frame time at 1920x1080 in the same run, median: F-16 12.6 ms, MiG-29 13.6 ms. Whole suite under 4.6 GB while the bake ran: 261 of 262 passed; `cape_navigation` waits 45 frames for districts to load and passed alone. `viper.gd` also passed on a real display.
- Risk: item 3 (the ball shader, the seat script, the light baker and `station.gd` are shared with the other jets). Checked by the unchanged text of the ball, equal hashes of the other seats and of the MiG-29 front, and the cockpit tests of every jet.
- Next: the user tries it; push and merge on request.
- Independent check of the code shared with the other jets (high-risk item 3): pass. It found two checks lost with the move of the F-16 to baked light (night lamps of optics.gd, live `finish_map` of station.gd); both now live in `tests/warthog_cockpit.gd`, seen failing on a copy with those lines removed. The left hood flood of the MiG-29 is back at its old aim in `cockpit_light.py`; its committed sheets never changed. Commit: 033a0d6.
- Native review: due only through the named risk item 3. Its start was refused with `lens_context_budget_exceeded` (the evidence of d929a95..98bc92d is larger than its limit, and 6f511cb alone holds the shared code), so no review ran and none approved this change. The independent check above covers the shared code.
