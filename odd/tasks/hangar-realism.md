# Photorealistic hangar

Hangar 07 rebuilt at the level of the aircraft models: people, vehicles, equipment, building, surfaces and light.
Branch `feat/hangar-realism` from main caf324e. Delivery `ask-on-risk`, forecast ~3000 authored lines plus models and textures. Tests: `python3 tests/run.py`; the hangar ones are `showroom hangar_startup maintenance mechanics boarding walkaround studio turbines`.

## Specs

- S1: "Can we improve the quality of the hangar models?"
- S2: "the mechanics, trucks, hangar, etc...": the ground crew, the tow tractor, the scissor lift, the equipment around them and the building itself.
- S3: "make it more photorealistic to be inline with the aircraft moddels".
- S4 (standing): what the hangar does stays: views, orbit, walk around, loadout, lighting modes, clearing the crew, canopy, start-up with opening doors; every aircraft fits; memory limit in place; material from elsewhere only under free licences, with credit.

## Tasks

- [ ] T1 (S1-S3) Survey of today's hangar, free sources, picture probe, baseline. Route: inline.
- [ ] T2 (S2, S3) Ground crew: scanned people with motion capture, in place of the figures; mechanic at the wheel, marshaller, inspector, driver, fitter at a bench. Route: delegated (L3).
- [ ] T3 (S2, S3) Tow tractor, scissor lift, boarding ladder and chocks with baked surfaces. Route: delegated (L3).
- [ ] T4 (S2, S3) Building, equipment along the walls, baked light, reflections, floor. Route: inline.
- [ ] T5 (S4) Seams, tests, walk-around obstacles, frame time, whole suite, docs, assessment. Route: inline.

## Log

- L1 (2026-12-25, original request): "Can we improve the quality of the hangar models? the mechanics, trucks, hangar, etc... make it more photorealistic to be inline with the aircraft moddels"
- L2 Today: figures, tractor, lift and cabinets are plain coloured solids of `models/service.py`; the building is scaled boxes in `stage.gd` with flat paint, no textures; light is one directional light, one edge light, two spots, four omnis and a flat ambient colour. Baseline with the Typhoon at 1920x1080: 10.8 ms of GPU time per frame.
- L3 Writer reason: parallel units with their own files (crew; vehicles and ladder), each several files long, while the building and its light are made inline.
- L4 Sources: Microsoft Rocketbox avatars and motion capture (MIT), Poly Haven models, textures and panoramas (CC0).
