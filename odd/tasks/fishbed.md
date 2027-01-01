# MiG-21bis

The twentieth aircraft of the fleet, id `Fishbed`: the supplied model with its folded landing gear brought to life, Soviet weapons, its place in every mode and a modelled cockpit of its own.
Branch `feat/fishbed` from main 8b8a05b. Delivery `ask-on-risk`, forecast ~6000 authored lines plus models and light sheets. Tests: `python3 tests/run.py --memory 7 <names>`.

## Specs

- S1: "lets make a new aircraft. the Mig-21. the file is in Downloads folder here 1972_mig-21bis.glb." The supplied model joins the hangar and flies: selection, canopy, moving surfaces, airbrakes, exhaust, lights, boarding, start-up, mechanic, flight figures, radio voice, campaign.
- S2: "I dont know if it has gears. If not, build them. They need to be very realistic" The legs, wheels, doors and wells look and move like those of the real aircraft: the main legs fold inward into the wing while their wheels stay upright and go into the fuselage, the nose leg folds forward; rams, links, hoses, paint, chrome, green hubs, grooved tyres and furnished wells after photographs.
- S3 (assumption, like the last jets): one store of the player's choice at every station, saved, with the weapons that a MiG-21bis carries, the three drop tanks of the model, two kinds of missile and the gun in flight.
- S4 (assumption, every other jet has one): a modelled cockpit with baked light and working instruments, at the level of the other nineteen, after pictures of the real one.
- S5 (standing): source credited with its licence; the download stays as it is; other jets, cities, wars and saved choices keep their behaviour; memory limit in place; own geometry and drawings, no brand names on parts.

## Tasks

- [x] T1 (S1, S5) Import script, rigged `models/local/fishbed.glb`, credits. Route: inline. Commit 57f1e55.
- [x] T2 (S2) Landing gear: unfolded and finished in Blender, wells, its own motion in the game, `tests/fishbed_model.gd`, `tests/fishbed_gear.gd`. Route: inline. Commit 57f1e55. RED: 62 errors on the first run of the gear test, then OK.
- [ ] T3 (S3, S5) Weapons and stations, hangar editor, `tests/fishbed_loadout.gd`. Route: inline.
- [ ] T4 (S1, S3, S5) Registered in every shared table, gun, missiles, campaign, docs, `tests/fishbed.gd`. Route: inline. Risk item 3 (shared fleet tables).
- [ ] T5 (S4) References and measures of the pictures. Route: collection delegated (L3), measures inline.
- [ ] T6 (S4) Cockpit models: front with gunsight, canopy, sides, seat. Route: to be decided after T5.
- [ ] T7 (S4) Station, systems, instrument faces, radar scope, tests.
- [ ] T8 (S4) Baked light, tuning against the pictures, overlap check, final bake. Route: inline.
- [ ] T9 (S5) Whole suite, frame time, docs, assessment, independent check of the shared tables.

## Log

- L1 (2027-01-01, original request): "lets make a new aircraft. the Mig-21. the file is in Downloads folder here 1972_mig-21bis.glb. I dont know if it has gears. If not, build them. They need to be very realistic"
- L2 The model: "1972 MiG-21bis" by OUTPISTON, CC BY-NC-SA 4.0, 25 meshes, about 193,000 triangles, in metres, nose to -Y. The belly looks closed, but the whole gear lies folded inside as loose parts: legs, links, doors, rams, brakes and wheels (0.70 m and 0.49 m). Three drop tanks, GSh-23 pack, outer pylons, airbrakes, flaps, ailerons and stabilators are parts of their own.
- L3 Writer reason: the collection of cockpit pictures runs beside T1 to T4.
- L4 References of the gear: an open main bay and the nose leg of MiG-21bis on Wikimedia Commons, and the walkaround of a MiG-21PFM at [ipms.nl](https://ipms.nl/walkarounds/walkaround-jets/walkaround-mig-21), 301 pictures; looked at only, nothing copied.
- L5 (2027-01-01, user, six pictures of a simulator's MiG-21bis cockpit): "cockpit images" They show the look to reach: turquoise paint with worn edges, the panel in three boards, sight with its paper table, scope in its hood, wire guards, red handles, map and frequency cards, and the red lighting at night (T5 to T8).
- L6 Collected references: 40 pictures with a handoff. The DCS manual (Russian), a mirrored layout table of the middle panel, weapon rules per pylon and flight figures. Real photographs of Finnish jets have a rebuilt middle panel: not to be copied there.
- L7 (2027-01-01, user): "also, look for DSC manuals on the mig21" Found: the public DCS MiG-21bis manual in Russian and an English guide; both read for the layout (L6).
