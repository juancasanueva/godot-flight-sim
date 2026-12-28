# TOTAL WAR in New York

Objective: the dynamic campaign of San Francisco gets a second theatre, New York, with its own places, forces, map, story and save.
Branch `feat/newyork-war`, delivery `ask-on-risk` (merge only when the user asks). Runner: `python3 tests/run.py --memory N <names>`, `XDG_DATA_HOME` in scratch.

## Specs

Quoted words are from the user or from the proposal they accepted (L1, L2). (A) marks an assumption.

- S1 "TOTAL WAR in the other cities": in New York **F3** offers TOTAL WAR beside the Dogfight, from the first briefing to the end of the war. "New York" is the first of them.
- S2 "I'd keep your San Francisco war as it is and give each city its own saved war": the war for the Bay plays as before, a war saved by an older version goes on, and each city has its own file. A war is never loaded into the wrong city.
- S3 "the Hudson and East River make a natural front line, with fighting around the bridges and Manhattan": places, roads over the real bridges and tunnels, forces of both sides, and a start that leaves both sides a chance (A: simulated wars without the player last as long as those in the Bay).
- S4 "JFK, LaGuardia and Newark are already in the game" and "I'd add one or two smaller real airfields, such as Floyd Bennett, the old naval air station": Floyd Bennett Field and Teterboro become airfields of New York, in free flight too.
- S5 The map of the war shows New York: relief, coast, streets, places and front, on the start page, in the campaign, in the briefing and in the air.
- S6 A sortie works like in the Bay: take-off, wingmen, targets, air defence, enemy fighters, reconnaissance, landing at any field of ours, ejection, report, replay. There is no carrier in New York (A); squadrons without a field go to a base outside of the map.
- S7 The towers of New York speak to the flights of the campaign, and the new fields have a tower (A).
- S8 The campaign no longer assumes the Bay anywhere, so that another city needs data only (A, for Cape Town later).
- Out of scope: Cape Town, Paris and Rio; a carrier in New York; shells and bombs that stop at the buildings of New York (they pass through them in its Dogfight too).

## Tasks

- [x] T1 (S2, S8) One theatre chosen by city: places, bounds, forces, stations, texts, save. The Bay unchanged. Inline.
- [ ] T2 (S4) Floyd Bennett Field and Teterboro in New York.
- [ ] T3 (S3) Theatre of New York: places, ways, forces; survey of the ground; balance by simulation. Inline.
- [ ] T4 (S5) Map: relief, coast and streets; limits and layout by theatre. Inline.
- [ ] T5 (S1, S6) Missions, sorties, traffic and texts in New York. Inline.
- [ ] T6 (S7) Voices of the towers.
- [ ] T7 (S1-S8) Docs, whole suite, independent check, assessment.

## Log

- L1 (2026-12-28) User: "What about this one you sugggested? : **TOTAL WAR in the other cities.** The campaign only exists in San Francisco. New York or Cape Town, with its coast and mountains, would make a great second front."
- L2 (2026-12-28) Question: "I checked the code, and TOTAL WAR can move to another city: the war rules don't depend on San Francisco, only the places, roads, airfields, maps and story do. I'd keep your San Francisco war as it is and give each city its own saved war. Which city should I build first?" Answer: "New York (Recommended)", described as "JFK, LaGuardia and Newark are already in the game, and the Hudson and East River make a natural front line, with fighting around the bridges and Manhattan. I'd add one or two smaller real airfields, such as Floyd Bennett, the old naval air station."
- L3 Map of the ties to San Francisco (read-only explorer): 300 direct reads of the constants in `theatre.gd`; per-city data in `war.gd`, `roster.gd`, `staff.gd`, `intel.gd`, `front.gd`, `screen/{map,start,ending,facts}.gd`; `traffic.gd` finds runways only in the Bay; `survey.gd` reads the forest and roads of the Bay; no carrier, no obstacles and no street picture in regional cities; `restore()` does not know the city; 34 voice clips missing for its towers.
- L4 Design: `theatre.gd` stays the board that everybody asks, but its data comes from `flight/campaign/theatres/<city>.gd`, chosen when the city is loaded. A theatre brings places, bounds, entries, home, forces, stations, away bases, pictures and words.
- L5 (T1) `theatres/plan.gd` explains every field, `theatres/bay.gd` holds the Bay, `Theatre.use(city)` fills the board. Proof that the Bay is unchanged: `war.save()` of three seeds (one per skill) after 1, 6 and 12 hours has the same hash before and after (9 of 9). campaign_land, air, screen, sortie, forces, tasks, exit and radio_war pass.
