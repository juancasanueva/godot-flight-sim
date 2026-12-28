# TOTAL WAR in Cape Town

Objective: the dynamic campaign gets a third theatre, Cape Town, with its own places, forces, map, story and save, and mountains that hide aircraft.
Branch `feat/capetown-war` from 742096d, delivery `ask-on-risk` (merge only when the user asks). Runner: `python3 tests/run.py --memory N <names>`, `XDG_DATA_HOME` in scratch.

## Specs

Quoted words are from the user or from the proposal they accepted (L1, L2). (A) marks an assumption.

- S1 "TOTAL WAR in the other cities" and "start on Cape Town": in Cape Town **F3** offers TOTAL WAR beside the Dogfight, from the first briefing to the end of the war.
- S2 "give each city its own saved war": the wars for the Bay and New York play exactly as before, their saves go on, and Cape Town has a file of its own. A war is never loaded into the wrong city.
- S3 "Cape Town is the natural third front": the invasion has landed on the beaches of False Bay and holds the Cape Flats with Cape Town International; the city, the harbour and the mountains stand (A). Places, roads, forces of both sides, and a start that leaves both sides a chance (A: simulated wars without the player last about as long as in the other cities).
- S4 "Table Mountain to hide behind": a battery sees nothing behind a mountain. That holds for flights near the player, as before, and in Cape Town also for the flights on the map, for the routes that the staff plans and for the threats that the briefing names.
- S5 "a long coast to defend": the invasion comes by sea in False Bay, has ships off the Atlantic side and holds Robben Island (A).
- S6 "most of the work would be designing the front itself: airfields, units and air defences": the player flies from Ysterplaat (A). Wingfield, the closed naval air station, and Youngsfield, the closed airfield in Ottery, become airfields of Cape Town, in free flight too (A).
- S7 The map of the war shows Cape Town: relief, coast, streets, places and front, on the start page, in the campaign, in the briefing and in the air.
- S8 A sortie works like in the other cities: take-off, wingmen, targets, air defence, enemy fighters, reconnaissance, landing at any field of ours, ejection, report, replay. Nobody of the war flies into a mountain. There is no carrier (A).
- S9 The towers of Cape Town speak to the flights of the campaign, and the new fields have a tower (A).
- Out of scope: Paris and Rio; a carrier; airfields higher than the 4 m at which the game puts every runway, such as Fisantekraal (125 m).

## Tasks

- [x] T1 (S6) Wingfield and Youngsfield in Cape Town. Delegated (parallel unit: scenery only). Commit a57deee.
- [x] T2 (S2, S4) Mountains in the war: heights of the ground, sight of the batteries, routes. Inline. Commit e7ed1ca, 9b21cba, 95d12c3.
- [x] T3 (S3, S5) Theatre of Cape Town: places, ways, forces; survey of the ground; balance by simulation. Inline. Commit 4f1c9fc.
- [x] T4 (S7) Map: relief, coast and streets. Inline. Commit 4f1c9fc.
- [x] T5 (S1, S8) Missions, sorties, traffic and texts in Cape Town. Inline. Commit 9b21cba, 95d12c3, 4f1c9fc.
- [x] T6 (S9) Voices of the towers. Inline. Commit 35df5e0.
- [x] T7 (S1-S9) Docs, whole suite, independent check, assessment. Commits e5abcbb, ab39852.

## Log

- L1 (2026-12-28) User: "What about this one you sugggested? : **TOTAL WAR in the other cities.** The campaign only exists in San Francisco. New York or Cape Town, with its coast and mountains, would make a great second front." New York came first and is on main.
- L2 (2026-12-28) Proposal: "If you want to keep going with TOTAL WAR, Cape Town is the natural third front, with Table Mountain to hide behind and a long coast to defend. The campaign is now built so each city plugs in its own war, so most of the work would be designing the front itself: airfields, units and air defences. Shall I start on Cape Town?" Answer: "yes, start on Cape Town".
- L3 Airfields inside the map (OurAirports, OpenStreetMap, Royal Navy Research Archive): Cape Town International; Ysterplaat, 1,585 m; Fisantekraal at 125 m above the sea; Wingfield, closed, four runways in 1945, the longest 02/20 with 1,420 yards; Youngsfield, closed, open grass today, runways unknown; strips at Morningstar and on Robben Island, too high or too short. Every jet of the game lifts off within 900 m (`tests/flight_model.gd`).
- L4 Design: Ysterplaat is 12.6 km from Cape Town International, as far from the front as Newark is (13.6 km). The mountains are data of the theatre, so the other cities do not change.
- L5 (T1) Wingfield (FAWF) gets 02/20 with 1,298 m and 23/05 with 960 m, Youngsfield (FAYF) 02/20 with 1,002 m. Both are cleared and levelled when the city loads, so the baked city stays as it is. Where 23/05 lies and how Youngsfield was laid out are estimates, as `scenery/cape/airports/README.md` says. cape_fields, cape_airports, cape_activity, cape_flight, runway_wear, airfield_life, the airports of New York and city_haze pass.
- L6 (T2) `cape.dat` holds the ground on cells of 250 m, in steps of 5 m, mean and highest. A battery sees an aircraft when no cell on the line is higher; the staff looks for routes in the shadow, and the briefing names only batteries that see the route. A city without these data takes the old way through the code. Proof: `war.save()` of three seeds after 1, 6 and 12 hours is the same as on main, for the Bay and for New York, 9 of 9 each.
- L7 (T3) 39 places, 22 of them ours. The front runs from Durbanville over Bellville, Athlone and Constantia to Noordhoek. Langa and Athlone start on our side, so that Ysterplaat is not at the front in the first hour. The road net knows two things that the streets do not show: the boat to Robben Island and the galleries of Chapman's Peak.
- L8 (T3) Balance, wars of four days without the player, six seeds: Recruit is won in 48 to 74 h, Veteran is open after 96 h in five of six, Ace is lost or nearly lost in 71 to 94 h in four of six. In New York Ace is nearly lost after 84 to 95 h. A second extra unit on Ace made it too hard and is gone.
- L9 (T3) The South African Army renamed its reserve regiments in 2019; the units carry the new names, from Wikipedia's "2019 renaming of South African National Defence Force reserve units".
- L10 (T5) A June war would be midwinter in Cape Town, while the light of the game is that of a summer morning. Every theatre has a date of its own now; Cape Town starts on 21 December. The calendar knows the length of months ("31 Jun" is now "1 Jul"), in the other cities too.
- L11 (T5) Jets of the war climb over a ridge ahead of them. With the mountains taken out of the data, `tests/capetown_sortie.gd` sees jets hit the ground ten times, with them never. Ysterplaat is 23 m wide, so wingmen stand in single file there.
- L12 (T4) The briefing draws the ground under the route, and the map shows red only where a battery sees a jet 130 m above the ground.
- L13 (T7) Whole suite: 310 of 310 on 4f1c9fc.
- L14 (T7) Independent check of 4f1c9fc against 742096d: the wars of the Bay and New York are identical to the byte, saves go on alike in both directions, S1 to S6 and S9 are met as far as they can be checked without the city. Two blockers: a turn that the player drags over Table Mountain kept its height, up to 910 m inside the rock (S8), and the briefing drew the way home through the ground, because it let the jets come down earlier than they do (S7).
- L15 (T7) Both fixed in e5abcbb. `Staff.lift` is the one place that puts a way high enough: for the staff, for turns dragged on the plan, on the map and in the air, and for the tracks of helpers that wait beside a mountain. A turn comes down again when it is moved to low ground; the height it was meant to have is kept as `meant` in its point. `Pieces.height` is the one answer to how high a way is, for the war, the briefing and the threats. This reaches the other cities too: a turn dragged over Midtown climbs over the towers, and their briefings draw the way home as it is flown. Their wars are unchanged, 9 of 9 fingerprints each, and so is Cape Town's, so L8 holds. `tests/campaign_heights.gd` failed before and passes now; 15 of 15 tests of the campaign, the sorties and the radio pass.
- L16 Left as it is, all of it older than this branch or small: patrols on their track get no warning in the briefing; the red area on the map ends at the first ridge; columns look fast on roads with a detour (Cape Town International to Belhar, 3.6 times the straight way); the map point of Table Bay Harbour lies 280 m out in the water, like two airfields of the Bay.
- L17 (T7) Recheck of e5abcbb: S7 closed, S2 holds, S8 closed for the case found, with a small gap left: on a long last leg the way down began too early and could cut a slope for 1 to 3 s, also when turning home. Closed in ab39852: `Staff.lift` also asks how high a jet has to be for its climb and its descent. The script of the recheck, 4,624 turns around each of the four fields, finds none in the ground (47 were more than 30 m deep before). Wars unchanged in all three cities, 15 of 15 tests pass.
- L18 (T7) Native review: the whole branch is larger than its context, so it read e7ed1ca..73d0039 (63 files, lens reliability), with the user's consent. Approved, no blocker. Its two remarks: in the air the point behind the jet keeps its height, so the leg that is being flown can be drawn through a slope after a drag (the player flies it by hand); and the map tool builds the sea of New York only to throw it away (its files for New York are the same as on main, to the byte).
