# YF-23 cockpit

New modelled cockpit for the YF-23, aircraft id `Widow`, with baked light and working instruments, at the level of the other seventeen. It is the last jet on the common dashboard.
Branch `feat/widow-cockpit` from main b5474cf. Delivery `ask-on-risk`, forecast ~4500 authored lines plus models and light sheets. Tests: `python3 tests/run.py`, `tests/widow_cockpit.gd`, `tests/widow_light.gd`.

## Specs

- S1: "lets make the YF-23 photorelaistic cockpit like all the others": the pilot's seat of the YF-23 gets its own modelled cockpit in place of the common dashboard, with working displays, up-front controller, head-up display, lamps, lights and start-up switches, like the other modelled cockpits.
- S2: "look at references from DCS and other sources": DCS has no YF-23 of its own, only a community mod; real photographs of the first prototype give shapes, colours and words, simulator pictures only show what the photographs hide.
- S3: the three attached pictures are the reference: the photograph of the real cockpit (YF23-cockpit-1) first, the simulator view (F-23_Cockpit_4) for head-up display, mirrors and lit displays, the old panel (fs9atf23) for the amber lights.
- S4 (standing): detail, materials and baked light of the last cockpits; a regular, truly circular bow; no sheets that flicker, no gaps, readable displays in low sun; mirrors in the default view; a closed view to the rear, also in the corners beside the seat.
- S5 (standing): the other cockpits, cities and missions keep their behaviour; memory limit in place; all geometry and drawing original, no brand names on parts.

## Tasks

- [x] T1 (S2, S3) References and measures of the photographs. Route: inline. Evidence: L2-L4.
- [x] T2 (S1, S4) Models: front, canopy, sides, seat. Route: front and canopy inline, sides and seat delegated (L5). Evidence: L6, L7. Commit fd4078b.
- [x] T3 (S1) Station, systems, faces and pages; registered in `interior.gd`. Route: inline. Commits 63fe4c9, 13018c5.
- [x] T4 (S4) Baked light, tuning against the photographs, overlap check, final bake. Route: inline. Commit 1e850a6.
- [x] T5 (S1, S5) Tests, and the tests and code of the common cockpit, which no jet uses any more. Route: inline. Evidence: L9, L12. Commits 13018c5, a8222cc, f296b8e.
- [x] T6 (S5) Docs, frame time, whole suite, assessment. Route: inline. Evidence: L10, L12, L13.

## Log

- L1 (2026-12-27, original request): "lets make the YF-23 photorelaistic cockpit like all the others. [Image: F-23_Cockpit_4-scaled-2623226265.jpg] [Image: fs9atf23zip-12-panel-f640.jpg] [Image: YF23-cockpit-1-3020880434.jpg] look at references from DCS and other sources"
- L2 References: two photographs of the cockpit of the first prototype, the user's and [one in the public domain](https://en.wikipedia.org/wiki/File:YF-23_cockpit.jpg); pictures of a simulator's F-23 ([Top Mach Studios](https://msfsmarket.place/aircraft/topmachstudios-yf-23)) and photographs of the second prototype outdoors. Looked at only, nothing copied. The cockpit is [based on that of the F-15E](https://en.wikipedia.org/wiki/Northrop_YF-23), with a centre stick and side throttles. DCS has no official YF-23.
- L3 What they show: a pale blue-grey panel under a black hood with a rolled edge; the up-front controller of the F-15E high in the middle, leaning out over the panel; two displays of six inches with twenty white keys, an air outlet under each; a pedestal with a box DATA ON / CONTRAST CONTROL outlined in orange-red over a third, pale display; side columns turned to the pilot with fire lights, landing gear, red and striped switch plates at the left, a standby ball in its own angled box, a tall engine display and a clock at the right; a striped T-handle on the left wall; dark blue-grey consoles; a stick on a ribbed silver cone; a sage cushion between striped yellow handles; a thick dark blue-grey bow with a row of small bolts along its inner edge.
- L4 (2026-12-27) Measures: the cameras of both photographs were solved together from the keys of the displays, whose pitch is 24 mm as on the F-15E, and from the symmetry of the cockpit; places seen in both agree within 1 to 8 mm. The panel leans 13.4 degrees like that of the F-15E, the consoles lie level 850 mm below the eyes, the sills 640 mm. The sides of the bow flare out: 359 mm from the middle 56 mm below the eyes, 443 at 214, 521 at 387; its plane leans 9.4 degrees forward at the top, and a circle of 408 mm closes it 150 mm above the eyes.
- L5 Writer reason for the sides and the seat: parallel units with their own files, built while the front and the canopy are written inline.
- L6 (2026-12-27) The sides (116,637 triangles) and the seat (121,600) came back from their writers. Rays from the seat, from 12 cm to each side and leaning ahead find no hole; what still shows sky is the real gap between the canopy frame and its grab handles. A loose screw beside the hood is gone, and the white tag of the striped T-handle touches it, as in the photograph.
- L7 (2026-12-27) Seen in the game beside the photograph, the panel, the footwells, the cushion and the knobs were too pale in the sun: their paints are 12 to 16 percent darker now.
- L8 (2026-12-27) The tables of keys and menu in `strike_page.gd` are variables now, so that the YF-23 can put its own pages beside the same frame of keys. The F-15E keeps its own; `strike_cockpit` passes.
- L9 (2026-12-27) No jet has the common dashboard any more. As with the jets before, what only the YF-23 used there is gone: `dashboard.gd`, `trim_kit.gd` and the digital dials of `panel.gd`. The plain binnacle, its rail of switches, lamps and mirrors stay for a jet without a model of its own, and the tests reach them with an aircraft called Plain.
- L10 (2026-12-27) Final light at 40 samples and 2048 pixels. Frame time in the cockpit, same view and window: 15.9 to 17.3 ms, beside 15.6 of the F-15E and 16.5 of the Su-15TM.
- L11 (2026-12-27) Every page, the menu and the small instruments of the F-15E, drawn with the code of the base and with the new one, are the same picture by picture; only the beam of the ground radar stands at another moment of its sweep.
- L12 (2026-12-27) An independent verifier went over the shared changes (the keys of the F-15E, the light script, the removed dashboard). The code of the game holds. Six flight tests still read the digital dials that are gone, and two checks of the common cockpit had become weaker; both are corrected in f296b8e, and `cockpit_kit` now also checks that no jet falls back to the common cockpit.
- L13 (2026-12-27) Whole suite: 291 of 292 passed. The other one, `mirage`, hung on the removed dials and was stopped by hand. With its correction it passes, and so do the 23 other tests that share the corrected checks (24 of 24).
