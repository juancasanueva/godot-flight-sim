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
- [x] T3 (S3, S5) Weapons and stations, hangar editor, `tests/fishbed_loadout.gd`. Route: delegated with T4 (L8). Commit 024fcdc. RED: the loadout test failed before the stores existed, then OK.
- [x] T4 (S1, S3, S5) Registered in every shared table, gun, missiles, campaign, docs, `tests/fishbed.gd`. Route: delegated with T3 (L8). Commit 024fcdc. Risk item 3 (shared fleet tables). Evidence: L11.
- [x] T5 (S4) References and measures of the pictures. Route: collection delegated (L3), measures inline. Evidence: L6, L9.
- [x] T6 (S4) Cockpit models: front with gunsight, canopy, sides, seat. Route: front and canopy inline, sides and seat delegated (L8). Commit 56c7984. Evidence: L12, L13, L14.
- [x] T7 (S4) Station, systems, instrument faces, radar scope, tests. Route: inline. Shared part: 315bbfb (risk item 3, L16). RED: 13 failures on the first run of `tests/fishbed_cockpit.gd`, then OK.
- [x] T8 (S4) Baked light, tuning against the pictures, overlap check, final bake. Route: inline. Commit 56c7984. Evidence: L15, `tests/fishbed_light.gd` OK.
- [ ] T9 (S5) Whole suite, frame time, docs, assessment, independent check of the shared tables.

## Log

- L1 (2027-01-01, original request): "lets make a new aircraft. the Mig-21. the file is in Downloads folder here 1972_mig-21bis.glb. I dont know if it has gears. If not, build them. They need to be very realistic"
- L2 The model: "1972 MiG-21bis" by OUTPISTON, CC BY-NC-SA 4.0, 25 meshes, about 193,000 triangles, in metres, nose to -Y. The belly looks closed, but the whole gear lies folded inside as loose parts: legs, links, doors, rams, brakes and wheels (0.70 m and 0.49 m). Three drop tanks, GSh-23 pack, outer pylons, airbrakes, flaps, ailerons and stabilators are parts of their own.
- L3 Writer reason: the collection of cockpit pictures runs beside T1 to T4.
- L4 References of the gear: an open main bay and the nose leg of MiG-21bis on Wikimedia Commons, and the walkaround of a MiG-21PFM at [ipms.nl](https://ipms.nl/walkarounds/walkaround-jets/walkaround-mig-21), 301 pictures; looked at only, nothing copied.
- L5 (2027-01-01, user, six pictures of a simulator's MiG-21bis cockpit): "cockpit images" They show the look to reach: turquoise paint with worn edges, the panel in three boards, sight with its paper table, scope in its hood, wire guards, red handles, map and frequency cards, and the red lighting at night (T5 to T8).
- L6 Collected references: 40 pictures with a handoff. The DCS manual (Russian), a mirrored layout table of the middle panel, weapon rules per pylon and flight figures. Real photographs of Finnish jets have a rebuilt middle panel: not to be copied there.
- L7 (2027-01-01, user): "also, look for DSC manuals on the mig21" Found: the public DCS MiG-21bis manual in Russian and an English guide; both read for the layout (L6).
- L8 Writer reason (parallelism, disjoint files): weapons with registration, side walls and seat are three units of behavior of many minutes each, launched beside the panel and the canopy. Each has its own files; git, `interior.gd` and this document stay with the parent.
- L9 Measures: the camera of a picture was solved until its dials came out round. The panel stands at 740 mm from the origin of the drawing and the eyes of the game 60 mm ahead of it, so its 66 degree lens frames the cockpit like the picture (`fishbed_shape.py`). The kits take that step as `ahead`; side walls and canopy of the Su-15 rebuilt with the changed kits are byte for byte the committed ones.
- L10 The receiver helper `hunters()` of the MiG-29 and the Su-15 was the same text twice; it moved to `glass_faces.gd`, where the MiG-21 finds it too.
- L11 T3 and T4 in review: 12,134 dumped lines of figures, stations and stores of the other nineteen jets are the same as before. Left as it is: in TOTAL WAR it drops four FAB-500, more than its two inner pylons hold, in the same way as the F-16 drops four GBU-24. The mechanic waits aside when a UB-32 hangs over his wheel; the rear airbrake stays shut above a tank. Spot check by the parent: `fishbed_loadout`, `fishbed`, `fishbed_gear`, `campaign_tasks` pass.
- L12 The four models fit: no look gets out between them from 90 places of the head (walls) and 45 (rear). First run of `tests/fishbed_cockpit.gd`: 13 failures. Two in the model: the back of the pad in the plane of the sight, and the tape of the horizon 1 mm behind its plate (a new check saw it, then it was moved). One in the view: a level or raised view skips the code that leans in, so the view ahead now looks 2.3 degrees down, and a cockpit can choose its own lens (`wide`, 60 degrees for all others, 66 here). The rest were wrong expectations of the test.
- L13 (2027-01-01, user, with the lower corners of both quarter windows circled): "this does not look correct. check the reference images" The references show a round corner outside the upper board, the lower edge of the window passing behind that board, no round tube, and a square air duct with rows of small holes from the foot of the ring to behind the board. T6 open again.
- L14 Window corner rebuilt: the edge is drawn by sight lines (`seen()`), turns with a round corner outside the upper board and goes on behind it; covers and deck of the boards are as wide as the hull; air duct with its holes, clip and bracket; thin sealant instead of a thick brown tube. RED: `check_corners` of `tests/fishbed_cockpit.gd` failed at 16 places on the old model, then OK.
- L15 Light against the six pictures: dark places are lifted threefold, not ninefold, which brought the shadows back; the enamel is a little bluer and paler (median hue, saturation and brightness of the turquoise compared in three bands); red lamps deeper, those of the consoles away from the wall.
- L16 Independent check of 8b8a05b..315bbfb (risk item 3, shared tables and helpers): no regression in the nineteen other jets; constants of 16 shared scripts only gain entries, 572 rows of weapons and fitness equal, old saves read and written the same, `approach()` differs by 0.0. One blocker in the new jet: in the campaign the MiG-21s of others flew with open gear bays, because their doors, the skin of the closed bays, hid with the wheels. RED: three places in `check_escorts` of `tests/fishbed.gd`, then OK (1b6e207). Base problem, not touched: parked campaign jets of every other type keep their legs folded.
