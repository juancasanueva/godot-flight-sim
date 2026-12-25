# Realistic pilots

The pilots in every seat rebuilt at the level of the hangar's ground crew.
Branch `feat/pilot-realism` from main ef08387. Delivery `ask-on-risk`, forecast ~900 authored lines plus models and textures. Tests: `python3 tests/run.py`; the closest are `rig ejection flight_deck hangar_startup boarding studio`.

## Specs

- S1: "The pilot we had now look a bit unrealistic when compared to the mechanics."
- S2: "Make the pilot realistic like the mechanics".
- S3 (standing): the pilot keeps its contract: `FlightSuit` and `FlightHelmet` of `models/aircrew.glb` in every seat of every aircraft, helmet turning at the neck pivot, **U** to show or hide, ejection with the same person; no sticking out of canopies, seats or fuselages; memory limit in place; material from elsewhere only under free licences, with credit.
- S4: "the helmet does not look like a fighter pilot"; "look at some images"; reference photo of an F-16 pilot: matte camouflaged shell with a padded brow over a dark mirrored visor, light grey hard mask with studs, fat black ribbed hose, black straps with buckles.

## Tasks

- [x] T1 (S1, S2) Seated person from a scan with flight suit, G-suit, gloves, harness, vest, name tag and patches. Route: inline. 5367e58, 8fb0ea9.
- [x] T2 (S1, S2, S4) Helmet with mirrored visor, oxygen mask, hose and the face behind them. Route: inline. 8fb0ea9.
- [x] T3 (S3) Fit in all 18 aircraft, ejection poses, frame time. Route: inline. d7b495f, 51c1c6f, c6ff04a.
- [x] T4 (S3) Tests, whole suite, docs, assessment. Route: inline. 51c1c6f, a4282a9, c6ff04a, a1545d6, 96707fc.

## Log

- L1 (2026-12-25, original request): "one more thing. The pilot we had now look a bit unrealistic when compared to the mechanics. Make the pilot realistic like the mechanics"
- L2 Today: one procedural figure without textures (`models/aircrew.py`), swapped into every seat by `flight/airframe/trim.gd` (`_fit_seat`), and copied by `models/ejection.py`.
- L3 Base: the coverall of Microsoft Rocketbox Construction_Male_03 (MIT), as for the mechanic; flight gear is modelled. No writer reason: suit, helmet and fit depend on each other.
- L4 (2026-12-25, user): "the helmet does not look like a fighter pilot"; "look at some images"; then the photo described in S4. Shell, visor and mask rebuilt after it; the photo stays out of the repository.
- L5 In the exported seats the new pilot would sit inside the F-16's backrest and touch the canopy of the F-16, F/A-18 and MiG-29. Each seat now has recline, height and depth in `trim.gd` (`SEATS`, `REAR_SEATS`), found by sliding the body back to the first contact with the exported seat. `tests/aircrew.gd` fails on the old code: F-16 16 of 16 chest points inside the backrest, helmets of F-16, F/A-18 and MiG-29 without headroom.
- L6 Shared hangar scripts (`crew.py`, `vehicles_surface.py`, `vehicles_art.py`) got optional arguments. Old and new built mechanic, marshaller and ladder: same bytes, except the mechanic's tool sheet and one attribute of `mechanic.glb`, which also differ between two runs of the old script.
- L7 Cost on the Radeon 860M at 1600x900: 0.6 ms with the camera 3 m from the cockpit, within noise at 10 m (LOD: 55k and 26k triangles).
- L8 Independent check of ef08387..a4282a9: no blockers, shared scripts unchanged by default. Four minor findings, fixed in c6ff04a: the Su-15 and F-4E helmets touched the headrest; enemy fighters had no visible pilot (`_append_textured` drops parts without a texture, and the Su-35 canopy was opaque); the seat test accepted misplaced pilots; a comment about the F-16 cushion.
- L9 Native review of 5367e58 (reliability): approved and acknowledged, one informational note on the glove colours, fixed in a1545d6. 8fb0ea9, d7b495f, 51c1c6f and a4282a9..a1545d6: medium or passive, not due.
- L10 Whole suite: 278 of 278 at a4282a9 and again at a1545d6.
