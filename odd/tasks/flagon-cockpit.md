# Su-15TM cockpit

New modelled cockpit for the Su-15TM, aircraft id `Flagon`, with baked light and working instruments, at the level of the other sixteen.
Branch `feat/flagon-cockpit` from main 6fcc42a. Delivery `ask-on-risk`, forecast ~4500 authored lines plus models and light sheets. Tests: `python3 tests/run.py`, `tests/flagon_cockpit.gd`, `tests/flagon_light.gd`.

## Specs

- S1: "lets do the Su-15 cockpit": the pilot's seat of the Su-15TM gets its own modelled cockpit in place of the common dashboard, with working instruments, radar scope, gunsight, lamps, lights and start-up switches, like the other modelled cockpits.
- S2: "Does DCS have a Su15? of not use photo references": DCS has none, only an AI aircraft of the community, so the layout, shapes, colours and Russian words come from photographs (L2, L3).
- S3: the attached picture (screenshot-2646825734.jpg) is the reference for what the photographed aircraft has lost: the hooded radar scope and the sight that hangs from the crown.
- S4 (standing): detail, materials and baked light of the last cockpits; a regular, truly circular bow; no sheets that flicker, no gaps, readable displays in low sun; a mirror in the default view; a closed view to the rear.
- S5 (standing): the other cockpits, cities and missions keep their behaviour; memory limit in place; all geometry and drawing original, no brand names on parts.

## Tasks

- [x] T1 (S2, S3) References and measures of the photographs. Route: inline. Evidence: L5.
- [x] T2 (S1, S4) Models: front, canopy, sides, seat. Route: front and canopy inline, sides and seat delegated (L4).
- [x] T3 (S1) Station, systems, faces, radar pages and sight; registered in `interior.gd`. Route: inline.
- [x] T4 (S4) Baked light, tuning against the photographs, overlap check, final bake. Route: inline.
- [x] T5 (S1, S5) Tests, and the tests that use the Flagon as sample of the common cockpit. Route: inline.
- [x] T6 (S5) Docs, frame time, whole suite, assessment. Route: inline.

## Log

- L1 (2026-12-26, original request): "lets do the Su-15 cockpit. Does DCS have a Su15? of not use photo references". Then, without text, one picture (screenshot-2646825734.jpg): a simulator's Su-15TM seen from the pilot's seat.
- L2 References: fifty photographs of the complete cockpit of a Su-15TM kept at the technical university of Novosibirsk, with captions ([igor113, 2024](https://igor113.livejournal.com/1889729.html)); looked at only, nothing copied.
- L3 What they show: a black panel with white print, stepped at its upper left for a hooded compass; round dials in two columns, a big horizon, two lamp panels of ten windows and a third one; a tray for the radar scope behind the panel; turquoise blue walls and floor, black consoles, yellow and green toggle tips, red handles on the seat, a brown leather seat back and headrest, green pedals; an oval windscreen in a bolted black frame; a round bow with a grooved rubber seal; tubes with open ends at both feet of the bow.
- L4 Writer reason for the sides and the seat: parallel units with their own files, built while the front and the canopy are written inline.
- L5 (2026-12-26) Measures: the cameras of the photographs were solved with places on the flat panel pinned to one plane; the mean error is about 3 pixels. The bow is a true circle of 300-310 mm inside, leaning 11 degrees forward at the top, its middle 82-98 mm below the eyes; the tubes at its feet are 30 mm wide; the inner edges of the sills lie 365-377 mm out, 285 mm below the eyes.
- L6 (2026-12-26) The front and the canopy are built and viewed together with the first state of the sides. Names of needles must differ over all four models, so those of the panel became BUS and FLOW.
- L7 (2026-12-26) The sides (147,205 triangles) and the seat (151,063) came back from their writers. Seen together, the skirt of the canopy poked through the walls and was widened; a hairline slot over the rubber of the bow showed from a moved head and got a strip behind it. The map of rays from the seat, and from 12 cm to each side, is closed. The scope case had a lid over the picture and is now open.
- L8 (2026-12-26) Baked light saturates paint: turquoise, leather and black were set paler and greyer than on the photographs, and `LIFT` of the front raised to 8/.17, so that the panel can be read in its own shade.
- L9 (2026-12-26) The Su-15 is the first cockpit with one display. The start and the key `=` took a second one for granted: `switches.gd` now borrows the last display there is, and `fulcrum_displays.gd` lets both keys turn it. Shared code, unchanged for jets with two displays. Risk item 3.
- L10 (2026-12-26) The YF-23 is now the sample of the common cockpit in the tests, since the Su-15 no longer has it. The rows of the Flagon in `dashboard.gd` and `trim_kit.gd` are gone; dumps of the meshes of the other two jets there are the same as before.
- L11 (2026-12-26) Final light at 40 samples and 2048 pixels. Checks: `flagon_cockpit`, `flagon_light`, the 14 tests of the other cockpits and the shared code pass. Frame time at 1920x1080: 15.1-16.8 ms, beside 16.7-17.1 ms of the Mirage 2000 and 13.9-15.5 ms of the MiG-29. The shared change for one display (item 3) was read and probed by an independent verifier: every claim holds; it asked for a test that the lent page comes back, which is in `check_start`.
- L12 (2026-12-26) Whole suite: 290 of 290 tests passed in 15 min 56 s. Commits: 1203d9e (one display), 03db0d8 (models and light, T2 and T4), ec75ada (station and tests, T3 and T5), 0c0b7db (docs, T6). Native assessment of 6fcc42a..0c0b7db: medium, no review due (`under_budget`). Open: push and merge, for the user to decide.
