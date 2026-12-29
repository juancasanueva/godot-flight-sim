# Dassault Rafale M

The last aircraft of the fleet, id `Rafale`: the supplied model, its French weapons, its place in every mode and a modelled cockpit of its own.
Branch `feat/rafale` from main 95b312f. Delivery `ask-on-risk`, forecast ~5500 authored lines plus models and light sheets. Tests: `python3 tests/run.py --memory 7 <names>`.

## Specs

- S1: "lets do the last aircraft. the Rafale in the Downloads folder dassault_rafale_m_-_fighter_jet_-_free.glb" The supplied model joins the hangar and flies: selection, gear, canopy, moving surfaces, exhausts, lights, boarding, start-up, mechanic, flight figures, radio voice, campaign.
- S2 (assumption, like the Gripen, the Typhoon and the Mirage): one store of the player's choice at every station, saved, with the weapons that a Rafale M carries: MICA, Meteor, guided bombs, pod and the drop tanks of the supplied model; two kinds of missile and the gun in flight.
- S3 (assumption, every other jet has one): a modelled cockpit with baked light and working displays, at the level of the other eighteen, after pictures of the real one.
- S4 (assumption): it is the naval version, so its tail hook comes down for the carrier.
- S5 (standing): source credited with its licence; the download stays as it is; other jets, cities, wars and saved choices keep their behaviour; memory limit in place; own geometry and drawings, no brand names on parts.

## Tasks

- [x] T1 (S1, S4, S5) Import script, rigged `models/local/rafale.glb`, credits, `tests/rafale_model.gd`. Route: inline. Commit afea69c, test in 83a93bf.
- [x] T2 (S2, S5) Meteor, AASM, Exocet and SCALP drawn in Blender, ten stations, hangar editor, `tests/rafale_loadout.gd`. Route: inline. Commits afea69c and 83a93bf.
- [x] T3 (S1, S2, S4, S5) Registered in every shared table, hook, gun, missiles, campaign, docs, `tests/rafale.gd`. Route: inline. Risk item 3 (shared fleet tables). Commit 83a93bf.
- [x] T4 (S3) References and measures of the pictures. Route: collection delegated (L3), measures inline. Used in 726238b.
- [x] T5 (S3) Cockpit models: front with head-up display, canopy arch, sides, seat. Route: front and canopy inline, sides and seat delegated as parallel units. Commit 726238b.
- [x] T6 (S3) Station, systems, faces, display pages, tests. Route: delegated. Commit 2f91184.
- [x] T7 (S3) Baked light, tuning against the pictures, overlap check, final bake. Route: inline. Commit 726238b, test in 2f91184.
- [x] T8 (S5) Whole suite, frame time, docs, assessment, independent check of the shared tables. Route: inline, check delegated. Mended in e6308e7 and 3c739ad.
- [x] T9 (S3) The refuelling probe after the real one, on a fuselage of its own to stand on. Route: inline.

## Log

- L1 (2026-12-29, original request): "lets do the last aircraft. the Rafale in the Downloads folder dassault_rafale_m_-_fighter_jet_-_free.glb"
- L2 The model: "Dassault Rafale (M) - Fighter Jet - Free" by bohmerang, CC BY-NC-SA 4.0, 10 meshes, 40,764 triangles, units of 0.1 m, nose to +X. Deployed and stowed gear, tail hook, launch bar, refuelling probe, rails and two drop tanks. The hinge lines of rudder, elevons and canards are edges of the mesh. The twin nose wheels stand 0.33 m lower than the main ones.
- L3 Writer reason: the collection of pictures runs beside T1 to T3.
- L4 (2026-12-29, user, verbatim): "you can reuse the Mirage 2000 weapons". MICA and Magic 2 come from the Mirage's file, GBU-12, GBU-24 and the pod from the shared packs.
- L5 (2026-12-29, user, verbatim): "make sure we can use it in TOTAL WAR as well". Goes into T3: a row in the roster, its own ground weapons, a test as the player's jet in every theatre.
- References gathered (T4): 45 pictures and a handoff. The naval version has 13 stations (the forward one of the centreline is missing); the model shows rails and pylons for ten of them: tips, outer and inner wing, rear fuselage, centreline, pod below the starboard intake. The canopy is hinged on the starboard side and takes the glass behind the pilot with it. The main legs fold forward; the doors in front of them shut again once they are down.
- T3 evidence: rafale, rafale_model, rafale_loadout, boarding, maintenance, canopies, campaign_air, campaign_theatres and campaign_tasks pass; the wars of the three theatres are drawn as before (same fingerprints as 95b312f). 63 of 68 fleet tests passed at the first run. Mended after it: the legs of regional aircraft (`rig.gd` read a field that their trim does not have), a unique engine response, the pilot 0.2 m inside the seat, the list of jets without a classic airbrake. Open until T6: `cockpit_kit` and the geometry line of `aircraft_live`, which ask for the cockpit.
- T4 evidence: the camera of the best picture of the real panel was solved from its head-up display (30 x 22 degrees) and checked with the rectangles of the displays: eye at the origin, 31.3 degrees down. Panel, displays, coaming and head-up display are measured in millimetres from the eye. Consoles and hook-down pictures of the real one were not found; those parts follow the written descriptions.
- Writer reason (T5): sides and seat are parallel units with files of their own, beside front and canopy inline.
- Assessment of afea69c and 83a93bf together (base 95b312f): medium, `under_budget`, no review due.
- Writer reason (T6): context backstop, and it runs beside T5 with files of its own.
- T5, front and canopy: no hole below the sills from seven places of the head, no two sheets in one plane that the pilot can see.
- T5, sides and seat (delegated): done within their own files. The slit ahead of the stick and the sheets in one plane were mended by the writer; gaps measured from eleven places of the head: none below the sills.
- T6 (delegated): station, displays and tests done; rafale_cockpit, cockpit_kit, rafale, cockpit_optics, cockpit, aircraft_live, typhoon, finish and showflight pass. Median GPU frame 16.0 to 16.4 ms, Typhoon and Gripen 17.4.
- T7: knobs, grips, head-up posts and display rim took the tones measured in the photograph. The final light at 2048 pixels needs more than 3.5 GB: one part at a time.
- T8: independent check of the shared tables delegated (risk item 3), base 95b312f.
- Independent check (base 95b312f): S1, S4 and S5 pass, S2 failed. The other jets, 54 saved wars and 324 new ones are as before. Two blockers, reproduced with tests and mended in e6308e7: the weapons page of the Rafale opened outside its ten stations after the last pylon of the A-10; warships took the Exocet for a missile against radars (22 of 60 went astray, now none). The word for the MICA in the briefing says that it follows heat or radar.
- Left as it is, like all jets without weapons of their own in the pack: in flight AASM and Exocet have the shape of a GBU-24 and an AGM-88.
- T7 evidence: final light of the four parts at 2048 pixels and 40 samples; pictures by day, at night and leaning in, compared with the photograph. rafale_light, rafale_cockpit, rafale, cockpit_kit, radio_war and widow_light pass.
- T8 evidence: whole suite on 2f91184, 316 of 316 tests in 23 minutes. Recheck of e6308e7: both blockers gone, other weapons and jets as before over 500 shots each, 11,480 changes between jets without a station out of range.
- Found by the recheck and mended: in the campaign the displays called the AASM GBU24 and the Exocet AGM88. The picture of the weapons now carries the name that the armourers use. After it: rafale_cockpit, mirage_cockpit, viper and 23 cockpit and campaign tests pass; a patrol and a strike against ships flown in the wars of New York and Cape Town.
- Seen on the way, older than this feature and left alone: with a GBU-24 in the campaign, the Hornet lights its A/A lamp and the Su-35 its AA word.
- Assessment of the branch: medium, no review due. Push and merge are the user's decision.
- L6 (2026-12-29, user, verbatim, with a picture of the cockpit): "This is suposed to be re refueling probe but it look really bad"
- T9 evidence: the old tube turned toward the pilot instead of ahead and ended in the air. The new one was measured along the sight lines of the photograph from the pilot's eyes: a flattened mast that leans forward, one elbow, and a round nozzle straight ahead with its joints, collar, latches, dark soft tip and the lamp on the elbow. The two sensor heads got their drop-shaped housings. check_probe in rafale_cockpit failed before.
- T9 checks: compared with the photograph from its own camera; pictures in the game by day and at night; canopy light baked again; rafale_cockpit, rafale_light, rafale and cockpit_kit pass.
