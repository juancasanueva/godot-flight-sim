# Weapons for the Mirage 2000

Arm the Mirage 2000 with the weapons of two supplied models and the guided weapons the game already has.
Branch `feat/mirage-weapons` from main f29ec07. Delivery `ask-on-risk`, forecast ~600 authored lines plus one model. Tests: `python3 tests/run.py --memory 7 <names>`.

## Specs

- S1: "The Mirage 2000 does not have any weapons in the hangar. Use the weapons in these models (in Downloads folder) mirage_2000-5f_with_samp_type_25.glb and dassault_mirage-5f.glb" The hangar offers the SAMP Type 25 bomb of the first and the MICA and Magic 2 of the second, one choice per station, saved like the choices of the Gripen and the Typhoon.
- S2: "Also, allow other weapons to the mirrage, like the GBUs" The stations also take the guided bombs and missiles of the packs in the game, where they fit.
- S3 (assumption): "Do not add any weapons yet. We will do that later." (2026-12-19) kept the jet unarmed in flight as well. Now it has its guns and missiles in flight, in missions and in the campaign, like every other jet.
- S4 (standing): both sources credited with their licences; the downloads stay as they are; the eight original pylons stay; other jets keep their stations, saved choices and weapons.

## Tasks

- [x] T1 (S1, S4) Model file with the three weapons and the centre pylon, import script, credits. Route: inline. Commit 1e09294.
- [x] T2 (S1, S2, S4) Stations, hangar editor, saved choice. Route: inline. Commit 1e09294.
- [x] T3 (S3, S4) Guns and missiles in flight, cockpit, campaign, docs. Route: inline. Commit 9e1fa7e, and the fixes of L8.

## Log

- L1 (2026-12-27, original request): "The Mirage 2000 does not have any weapons in the hangar. Use the weapons in these models (in Downloads folder) mirage_2000-5f_with_samp_type_25.glb and dassault_mirage-5f.glb"
- L2 (2026-12-27, sent while the models were being read): "Also, allow other weapons to the mirrage, like the GBUs"
- L3 (2026-12-27) `mirage_2000-5f_with_samp_type_25.glb` by Jeyhun1985, CC BY 4.0: nine SAMP Type 25 on nine pylons. `dassault_mirage-5f.glb` by OUTPISTON, CC BY-NC-SA 4.0: four MICA below the fuselage, two Magic 2 below the wings. Both are Mirage 2000-5F in metres, nose to the other side than ours, 0.80 m further forward and 0.19 m lower. Our model has eight pylons in the same places, but none on the centreline.
- L4 (2026-12-27) Nine stations: the eight pylons of the airframe and one on the centreline that comes and goes with its store. The centreline pylon is a child of each store there. The GBU-12 does not fit around the belly, its fins would reach into the fuselage. The hangar needed a fifth focus point for the loadout view, found by the pictures.
- L5 (2026-12-27) In flight the shells come from the two 30 mm guns that lie in troughs below the intakes of the model, x ±0.32 z -1.6, by turns. The word "unarmed" is gone from the gunnery code, no jet needs it. The armament panel names CAN, MAG, MIC and AGM or GBU over its keys P1 to P4, which the model already had.
- L6 (2026-12-27) Campaign (assumption): skill .85 against aircraft, .75 against the ground, none against radars, because no anti-radar missile fits its stations. Still the best jet for pictures, now with two Magic 2 and two MICA beside the camera.
- L7 (2026-12-27) RED seen in gun_rounds, gunnery, mirage, mirage_cockpit, campaign_air; GREEN in all of them, campaign_tasks, mirage_loadout, and the loadouts of the other jets, fleet, showroom.
- L8 (2026-12-27) Independent check of the shared code (risk item 3): 86,529 comparisons with the base for the other 17 jets without a difference, wars and saved files of the base version load. Two small findings, both fixed with a test: looking at the Mirage reset the chosen station of the Gripen and the Warthog, and the armament panel lit a key without a word in a duel. The native assessment of f29ec07..9e1fa7e: medium, not due (under_budget).
- L9 (2026-12-27, user, after the first flight): "now that the Mirage 200 was weapons, in Total War, we can use it for more things than just reconaissance" Already so since 9e1fa7e. Measured over twelve wars, first two hours, tasks of a Mirage squadron: 18 patrols, 17 escorts, 17 interceptions, 12 airfield attacks, 11 strikes, 12 attacks on ships. Now held by tests: campaign_air asks for tasks of both kinds, campaign_tasks flies the airfield raid with the Mirage and its GBU-24.
- L10 (2026-12-27, user): "yes" to the whole suite, push and merge. Suite at 5c35e3d: 296 of 297 in 29 min. `maintenance` found the mechanic's head inside the SAMP Type 25 above the right wheel. He now bows .38 there, and rolls 1.6 m aside for a GBU-24 or a large JDAM. RED then GREEN in `maintenance` for every store of that station. The change touches only the hangar, so the 66 tests that open it ran again instead of all 297.
