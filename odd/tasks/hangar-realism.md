# Photorealistic hangar

Hangar 07 rebuilt at the level of the aircraft models: people, vehicles, equipment, building, surfaces and light.
Branch `feat/hangar-realism` from main caf324e. Delivery `ask-on-risk`, forecast ~3000 authored lines plus models and textures. Tests: `python3 tests/run.py`; the hangar ones are `showroom hangar_startup maintenance mechanics boarding walkaround studio turbines`.

## Specs

- S1: "Can we improve the quality of the hangar models?"
- S2: "the mechanics, trucks, hangar, etc...": the ground crew, the tow tractor, the scissor lift, the equipment around them and the building itself.
- S3: "make it more photorealistic to be inline with the aircraft moddels".
- S4 (standing): what the hangar does stays: views, orbit, walk around, loadout, lighting modes, clearing the crew, canopy, start-up with opening doors; every aircraft fits; memory limit in place; material from elsewhere only under free licences, with credit.

## Tasks

- [x] T1 (S1-S3) Survey of today's hangar, free sources, picture probe, baseline. Route: inline. Commit: cddb690.
- [x] T2 (S2, S3) Ground crew: scanned people with motion capture, in place of the figures; mechanic at the wheel, marshaller, inspector, driver, fitter at a bench. Route: delegated (L3). Commit: 8c84d71.
- [x] T3 (S2, S3) Tow tractor, scissor lift, boarding ladder and chocks with baked surfaces. Route: delegated (L3). Commits: 64185a6, 7ef9be9.
- [x] T4 (S2, S3) Building, equipment along the walls, baked light, reflections, floor. Route: inline. Commit: 0650616.
- [x] T5 (S4) Seams, tests, walk-around obstacles, frame time, whole suite, docs, assessment. Route: inline. Commit: 4d46933.

## Log

- L1 (2026-12-25, original request): "Can we improve the quality of the hangar models? the mechanics, trucks, hangar, etc... make it more photorealistic to be inline with the aircraft moddels"
- L2 Today: figures, tractor, lift and cabinets are plain coloured solids of `models/service.py`; the building is scaled boxes in `stage.gd` with flat paint, no textures; light is one directional light, one edge light, two spots, four omnis and a flat ambient colour. Baseline with the Typhoon at 1920x1080: 10.8 ms of GPU time per frame.
- L3 Writer reason: parallel units with their own files (crew; vehicles and ladder), each several files long, while the building and its light are made inline.
- L4 Sources: Microsoft Rocketbox avatars and motion capture (MIT), Poly Haven models, textures and panoramas (CC0).
- L5 T1-T4 result. People: five Rocketbox figures with recorded movement (mechanic at the wheel, marshaller, inspector, driver, fitter). Vehicles: tractor, lift, ladder and chocks with their own surfaces. Building: photographed surfaces and 29 scans of equipment, light worked out in Blender in four parts (lamps, day, sun, open doors), so the three moods and the opening doors mix it live.
- L6 Shade: `contact.gd` works out once per aircraft how much of each light still reaches the floor. The light on the aircraft reads the same sheet; it has to be told when the sheet is ready, or bellies stay black (found in the loadout view, pinned in `hangar_hall`).
- L7 Frame time with the Typhoon at 1920x1080: 12.6 ms of GPU time (10.8 before). Reflections worked out from the screen cost 3.7 ms and showed nothing the panoramas do not, so they are off.
- L8 The old kit (`service.glb`, `Service.blend`, `concrete.gdshader`) is gone. `models/service.py` stays as the shared shapes and paints of six other scripts; its remaining functions are unchanged (syntax trees compared with main, imported in Blender).
- L9 The help texts of the hangar stand on a soft shade of their own, because the walls are bright now.
- L10 Independent check of the shared code (service.py for its six importers, members removed from flight/director, removed files, controls of the hangar): pass, no blockers.
- L11 Whole suite: 277 of 277 pass in 12 min 26 s. Risk: item 3 (`service.py` serves six other scripts), covered by L10.
- L12 Review need by commit: 8c84d71 medium, 64185a6 high (calls two image converters), 7ef9be9 medium, 0650616 medium, 4d46933 passive. The whole branch is over the review budget, so only 64185a6 is offered for review.
- L13 Review of 64185a6 approved and acknowledged. Suggestions left open, all in the build scripts: end ring of an unrounded tube is slightly tilted, no message when a scan is missing or a pane is wider than the glass sheet, a switched-off seam term, red mark of the small fuel dial of the tractor at full instead of empty.
