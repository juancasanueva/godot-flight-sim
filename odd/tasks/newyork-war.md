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

- [x] T1 (S2, S8) One theatre chosen by city: places, bounds, forces, stations, texts, save. The Bay unchanged. Inline, 19185d6.
- [x] T2 (S4) Floyd Bennett Field and Teterboro in New York. Delegated (parallel unit), beaa339.
- [x] T3 (S3) Theatre of New York: places, ways, forces; survey of the ground; balance by simulation. Inline, b16f663 and e52986a.
- [x] T4 (S5) Map: relief, coast and streets; limits and layout by theatre. Inline, b16f663 and e52986a.
- [x] T5 (S1, S6) Missions, sorties, traffic and texts in New York. Inline, 1fb266e.
- [x] T6 (S7) Voices of the towers. Inline, 9479561.
- [x] T7 (S1-S8) Docs, whole suite, independent check, assessment. Inline, check delegated, 9ab6e84 and 3c71671.

## Log

- L1 (2026-12-28) User: "What about this one you sugggested? : **TOTAL WAR in the other cities.** The campaign only exists in San Francisco. New York or Cape Town, with its coast and mountains, would make a great second front."
- L2 (2026-12-28) Question: "I checked the code, and TOTAL WAR can move to another city: the war rules don't depend on San Francisco, only the places, roads, airfields, maps and story do. I'd keep your San Francisco war as it is and give each city its own saved war. Which city should I build first?" Answer: "New York (Recommended)", described as "JFK, LaGuardia and Newark are already in the game, and the Hudson and East River make a natural front line, with fighting around the bridges and Manhattan. I'd add one or two smaller real airfields, such as Floyd Bennett, the old naval air station."
- L3 Map of the ties to San Francisco (read-only explorer): 300 direct reads of the constants in `theatre.gd`; per-city data in `war.gd`, `roster.gd`, `staff.gd`, `intel.gd`, `front.gd`, `screen/{map,start,ending,facts}.gd`; `traffic.gd` finds runways only in the Bay; `survey.gd` reads the forest and roads of the Bay; no carrier, no obstacles and no street picture in regional cities; `restore()` does not know the city; 34 voice clips missing for its towers.
- L4 Design: `theatre.gd` stays the board that everybody asks, but its data comes from `flight/campaign/theatres/<city>.gd`, chosen when the city is loaded. A theatre brings places, bounds, entries, home, forces, stations, away bases, pictures and words.
- L5 (T1) `theatres/plan.gd` explains every field, `theatres/bay.gd` holds the Bay, `Theatre.use(city)` fills the board. Proof that the Bay is unchanged: `war.save()` of three seeds (one per skill) after 1, 6 and 12 hours has the same hash before and after (9 of 9). campaign_land, air, screen, sortie, forces, tasks, exit and radio_war pass.
- L6 (T2) Both fields appear in free flight, on the map and in the hangar of airports; 0 differences in the other cities. newyork_fields, nyc_airports, airfield_life, runway_wear pass.
- L7 (T3) `survey/` is split: `survey.gd` looks for spots, `bay.gd` and `regional.gd` know the ground of each kind of city; a rerun for the Bay gives a `bay.dat` identical to the byte. In New York columns drive over a net of the real streets, the landmark bridges (their roads are cut out of the street data, so they come from `Reserves.BRIDGES`) and the Lincoln and Holland tunnels.
- L8 (T3) Balance, wars of four days without the player: New York on Recruit is won after 40 to 55 h (Bay 60 to 72 h), on Veteran it stays open (11 to 21 of 39 places ours, Bay 19 to 28 of 30), on Ace three of eight are lost after 52 to 85 h and five go on with 6 to 17 places (Bay: six of eleven lost after 48 to 83 h). The first draft was too hard on Ace (lost in ten of twelve): the "1st Guards Tank" is gone, the "277th Bomber Regiment" has 8 jets instead of 12, and the "291st Motor Rifle" fights on Recruit too.
- L9 (T4) The heights of the relief show the rivers and marshes of New York as land, so `relief/ground.gd` takes water and streets from the scenery. `tests/campaign_theatres.gd` holds every city to what the war expects of it. The Bay is unchanged: the hashes of `war.save()` are the same 9 of 9, and nine campaign and radio tests pass.
- L10 (T5) `york.dat` also holds how high the roofs are, on cells of 400 m, taken from the buildings, towers and landmarks of the scenery. The staff plans above them, and wingmen, enemy fighters and civil traffic of the war stay above them. The Bay has no such data and flies as before: the hashes of `war.save()` are the same 9 of 9. `tests/newyork_sortie.gd` flies the war over New York; without the roofs its low passage over Midtown hits buildings 28 times, with them never.
- L11 (T6) The tower of New York speaks 70 lines more: the call signs of the campaign, its flights, and the runways of Floyd Bennett Field and Teterboro. Only `banks/york.res` changed.
- L12 (T7) Independent check of 9ab6e84 against f3f9da8: no blockers. 12 wars of the Bay on all skills go on alike in both versions, saves from before included; 98 checks of damaged and foreign files; 0 of 130 works and 0 of 2,783 posts on water; 290 orders of the player flown, none stuck. Fixed from its advice: a save whose city is no text is refused without a script error, and the texts say "most of Queens and Brooklyn", since Long Island City stands. Its two tests are kept as `campaign_saves` and `campaign_words`.
- L13 (T7) Correction of L8, whose runs stopped as soon as one side had only a few places left: played to the end, Recruit is won after 53 to 89 h (5 of 5), Veteran is open after 96 h with 16 to 33 of 39 places ours, and Ace is lost in three of five.
- L14 Left as it is: the time of a column depends on the straight distance between two places, so it looks fast where the road makes a detour (Rockaway to Kennedy, 2.3 times as long). A change would alter the war of the Bay.
- L15 (T7) Whole suite: 305 of 305 on 9ab6e84, then the campaign, radio and sortie tests again on the final version, 14 of 14. The war adds up to 2 ms of processor time per frame over New York and nothing measurable on the graphics card (11 to 18 ms at 1080p, as in free flight). Native assessment: high, because `bake.py` runs programs; the review did not start, since the branch is larger than its context (`lens_context_budget_exceeded`).
