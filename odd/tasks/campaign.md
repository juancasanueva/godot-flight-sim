# Dynamic campaign

TOTAL WAR becomes a persistent war over San Francisco Bay that goes on with or without the player, in the spirit of Falcon 4.0.
Branch `feat/campaign` from main 8e7c7ee. Delivery `ask-on-risk`, forecast ~7000 authored lines plus models. Tests: `python3 tests/run.py --memory 7 <names>`, one by one `godot --headless --path . -s tests/<name>.gd`.

## Specs

- S1: "We will transform the TOTAL WAR mission into a fully Dynamic military campaign, like Falcon 4.0 had." The war has its own clock, forces, orders and results on both sides; the player joins it by taking a seat in a flight.
- S2: "Capture and defend airports." Airfields change hands through ground forces; who holds one bases squadrons there. Attacks can close a field and engineers reopen it.
- S3: "Enemy air defenses and radar installations." Missile batteries with their own reach and radar, and warning radars whose loss blinds the enemy. In flight they really detect, track and shoot; they can be avoided low, jammed with chaff, and destroyed.
- S4: "Friendly squadrons launching from Alameda." Squadrons live at NAS Alameda, take off from its runways in flight, and fly their own missions beside the player.
- S5: "Changing front lines on the tactical map." The map shows the front as the ground war moves it.
- S6: "Intelligence, reconnaissance and mission planning." Enemy forces are known only as far as somebody saw them; reconnaissance finds them; the player can plan a mission of their own: target, task, aircraft, weapons, route.
- S7: "Persistent damage between missions." What was destroyed stays destroyed, on the map and in the world, until it is repaired; the war is saved to disk.
- S8: The attached picture (IMG_1619.PNG) is the reference for the campaign screen: date and clock with Pause, 1x, 5x, 30x, 120x and "Run to take-off"; Save and Main menu; a dark relief map with blue and red ground, the front, unit symbols, threat rings, routes and labels, "Layers", "Whole theatre" and "Hide panel"; tabs Tasking order, Forces, War diary and Strength; flights grouped in packages with callsign, aircraft, squadron and base, task, take-off, target, status and seats; filters All flights, My squadron, Open seats, Support and by task; a strip about the selected flight with steerpoints, weapons and fuel, threats on the route, who works with you, "Go to the briefing" and "Show on map". Looked at for structure only; nothing is copied.
- S9 (assumption): The theatre is the modelled San Francisco Bay, 36 by 51 km. Reach and speed of missiles are scaled to it. The invasion holds the peninsula from Half Moon Bay to South San Francisco and lands in Marin and Richmond; the defenders hold the city, Oakland and Alameda. The campaign replaces the old 12-minute TOTAL WAR sortie and keeps its place and medal on the mission board.
- S10 (assumption): Any open seat can be taken. A new campaign asks for the difficulty and for the aircraft of the player's own squadron, so that all eighteen jets can fight in it.
- S11 (assumption): Everything shown in flight is a function of the sortie clock, so that the replay works as in the other missions. The other missions, cities and cockpits keep their behaviour.
- S12 (standing): photorealistic models with original geometry or free licences with credit; no brand names; memory limit in place; readable screens; fights stay below the clouds.

## Tasks

- [x] T1 (S1, S2, S5, S9) Theatre and ground war: places, links, forces, orders, capture, supply, front line, clock, saving. Route: inline. RED: `tests/campaign_land.gd` without `war.gd`; GREEN: `CAMPAIGN LAND: OK`. Commits 28ed2c1, f71fa18.
- [x] T2 (S1, S3, S4, S6) Air war: squadrons, tasking order, abstract flights, air defence, damage and repair, intelligence. Route: inline. RED: `tests/campaign_air.gd` without `staff.gd`; GREEN: `CAMPAIGN AIR: OK`. Commits 8629233, d2200bb.
- [ ] T3 (S3, S7, S12) Models: air defence vehicles, radars, vehicles of both armies, airfield and depot structures with their ruins, craters. Route: delegated (parallel unit).
- [x] T4 (S5, S6, S8, S10) Campaign screen: map, tabs, details, briefing, planning. Route: delegated once the API of T1 and T2 stands (parallel unit). GREEN: `campaign_screen`; pictures of every page looked at.
- [x] T5 (S3, S4, S7, S11) The sortie: base for fights, forces around the player, SAMs, enemy and friendly fighters, wingmen, take-off and landing. Route: inline. Commit 48fb2f4 and the slices after it. GREEN: `campaign_sortie`.
- [x] T6 (S3, S6, S7) Weapons against ground: anti-radiation missile, guided bomb, reconnaissance camera. Route: inline. GREEN: `campaign_tasks`, `gun_range`.
- [x] T7 (S1, S7) Debriefing, pilot's logbook, medal, end of the war. Route: inline. GREEN: `campaign_sortie`, `campaign_tasks`.
- [ ] T8 (S1-S12) Balance, frame time, docs, suite, assessment. Route: inline.

## Log

- L1 (2026-12-27, original request): "lets implement a huge new feature. We will transform the TOTAL WAR mission into a fully Dynamic military campaign, like Falcon 4.0 had. Capture and defend airports. Enemy air defenses and radar installations. Friendly squadrons launching from Alameda. Changing front lines on the tactical map. Intelligence, reconnaissance and mission planning. Persistent damage between missions. [Image: IMG_1619.PNG]"
- L2 (2026-12-27) Findings: mission targets, locks, shots and hits run on the sortie clock (`flight/gunnery/range.gd`); the dogfight has the parts of an air battle (`flight/dogfight/`), but every enemy sees one player only. The scenery has five fields in the Bay: SFO, Oakland, NAS Alameda, San Carlos and Half Moon Bay, all with working runways (`flight/runway.gd`). The map frame is in metres with x -9,900 to 26,500 and z -16,000 to 34,900. `us_weapon_pack.glb` and `russian_weapon_pack.glb` hold bombs and missiles.
- L3 (2026-12-27) T1: the war is plain data (`pieces.gd`) moved by static functions (`land.gd`), so that nothing holds the war in a cycle and a save is the data itself. Ground war alone, 96 hours, five seeds each: Recruit drifts to victory, Veteran stays open, Ace is lost in 56 to 87 hours; about 55 ms per hour of war.
- L4 (2026-12-27) T2: tasking order (`staff.gd`), flights in the tables (`skies.gd`), what we know (`intel.gd`). With both wars, no player, 72 hours, four seeds each: Recruit won in about 63 hours, Veteran open with an advantage for us, Ace lost in 50 to 70 hours; 1400 and 700 sorties, 95 and 70 aircraft lost.
- L5 (2026-12-27) T5: whoever and whatever comes near leaves the tables and stands, drives, flies and shoots in the world (`sortie/`), then goes back. Other jets use light copies of their models (25 to 30 MB instead of 200). Simulation 0.3 to 1.3 ms per tick with about 300 targets. The old mission (`invasion.gd`, `planner.gd` and their three tests) is removed.
- L6 (2026-12-27) First pictures showed batteries on the freeway and radars inside trees: the survey now knows trees, roads and freeways, the real size of the models, and keeps the ground in front of shelters free for parked jets. Two airfields lie beside the edge of the map: in the campaign the player may fly 4.5 km past it, with a warning.
- L7 (2026-12-27) Flights in the tables came down to the ground after a third of the last leg; now at its end. Balance after that, 72 hours, three seeds each: Recruit won after 58 to 65 hours, Veteran open with 17 to 24 of 30 places, Ace open with 7 of 30.
- L8 (2026-12-27) What the order is about is marked in gold and **T** takes it first (5ef2a71). Planned routes flown without evasion: Recruit unharmed, Veteran loses half to nearly all of the jet over the front and nothing on a raid on SFO that keeps to its route. Frame time over the front 20.2 ms with the war and 16.7 without.
- L9 (2026-12-27) T3: the invader's vehicles are in (67690bf), looked at in the game beside those of the defenders and the installations. An independent check of the shared gunnery and dogfight changes (high-risk item 3) runs against 8e7c7ee.
