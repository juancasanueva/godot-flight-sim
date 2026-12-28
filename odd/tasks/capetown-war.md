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

- [ ] T1 (S6) Wingfield and Youngsfield in Cape Town. Delegated (parallel unit: scenery only).
- [ ] T2 (S2, S4) Mountains in the war: heights of the ground, sight of the batteries, routes. Inline.
- [ ] T3 (S3, S5) Theatre of Cape Town: places, ways, forces; survey of the ground; balance by simulation. Inline.
- [ ] T4 (S7) Map: relief, coast and streets. Inline.
- [ ] T5 (S1, S8) Missions, sorties, traffic and texts in Cape Town. Inline.
- [ ] T6 (S9) Voices of the towers. Inline.
- [ ] T7 (S1-S9) Docs, whole suite, independent check, assessment.

## Log

- L1 (2026-12-28) User: "What about this one you sugggested? : **TOTAL WAR in the other cities.** The campaign only exists in San Francisco. New York or Cape Town, with its coast and mountains, would make a great second front." New York came first and is on main.
- L2 (2026-12-28) Proposal: "If you want to keep going with TOTAL WAR, Cape Town is the natural third front, with Table Mountain to hide behind and a long coast to defend. The campaign is now built so each city plugs in its own war, so most of the work would be designing the front itself: airfields, units and air defences. Shall I start on Cape Town?" Answer: "yes, start on Cape Town".
- L3 Airfields inside the map (OurAirports, OpenStreetMap, Royal Navy Research Archive): Cape Town International; Ysterplaat, 1,585 m; Fisantekraal at 125 m above the sea; Wingfield, closed, four runways in 1945, the longest 02/20 with 1,420 yards; Youngsfield, closed, open grass today, runways unknown; strips at Morningstar and on Robben Island, too high or too short. Every jet of the game lifts off within 900 m (`tests/flight_model.gd`).
- L4 Design: Ysterplaat is 12.6 km from Cape Town International, as far from the front as Newark is (13.6 km). The mountains are data of the theatre, so the other cities do not change.
