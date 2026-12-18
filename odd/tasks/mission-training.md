# Missions and progression · feat/mission-training
Four self-contained training sorties with saved medals. Verify with Godot 4.8 headless and Vulkan.
Delivery: ask-on-risk, ~1550 authored lines forecast; local work units only.
## Specs
S1 "Air-to-air training against maneuvering AI opponents." Test opponents react and remain hittable.
S2 "Ground attack training scenarios." Test ground target selection, destruction and resets.
S3 "Escort missions with friendly aircraft." Test formation tracking, loss and arrival.
S4 "Low-altitude canyon challenges." Test ordered gates against terrain and clearance.
S5 "Mission briefings, objectives, medals and debriefings." Test launch, progress, failure, replay/retry, medals and bests across restarts.
## Tasks
T1 S1/S2 delegated, done (bf2d387): combat missions and range integration. Risk: item 3 (shared target poses and collision).
T2 S3/S4 delegated, done (2281874): escort and canyon scene logic, guidance and checks.
T3 S5 delegated, done (c9f0457): interactive mission board, briefings, HUD and results UI.
T4 S1–S5 inline, done (eccf6e3): lifecycle, persistence, shortcuts, integration tests and player guide. Risk: item 3 (shared flight and input).
T5 S1–S5 delegated, passed (eccf6e3): independent verification and related suite, parent checks visuals.
## Log
L1 lets now do this one:
## Missions and progression

- Air-to-air training against maneuvering AI opponents.
- Ground attack training scenarios.
- Escort missions with friendly aircraft.
- Low-altitude canyon challenges.
- Mission briefings, objectives, medals and debriefings.
L2 Base 314d8fe. T1–3 are disjoint multi-file units launched together. Parent owns connection to the live flight and saved records. Assumptions: all missions unlocked; accessible arcade training; normal free flight and range retained.
L3 T2 2281874: RED then GREEN mission_course; flight passed. Parent rerun GREEN. Assessment under_budget.
L4 T3 c9f0457: RED then GREEN mission_board headless and Vulkan at two viewport sizes. Parent rerun GREEN. Assessment under_budget.
L5 T1 focused tests RED then GREEN mission_combat (including real missile kills), gun_range and missiles passed. Parent rerun GREEN. T4 integrating and testing both before risk reviews.
L6 T4 RED F3 failed before implementation; GREEN missions headless and Vulkan. Inspected briefings, objectives, menu and results in rendered views. Tested score thresholds, persistence and retries.
L7 T5: 28/28 headless scripts passed. Independent checks confirmed S1–4, medal reload in a fresh process, free range and replay. S5 flyby crash debrief failed: persistent camera tracking hid the results. Moved crash before tracking, added G crash regression (RED to GREEN, headless and Vulkan); independent recheck passed for both camera modes.
L8 T1 bf2d387: 259 lines; T2 261 and T3 350 under_budget. High-risk review requested for shared range and scenarios. T4 383 lines staged for separate shared flight review.
L9 First review granted for 2281874 through bf2d387. Readability and reliability approved; acknowledgement consumed. Advisory follow-ups only: distinguish required formation seconds from flight duration, handle fractional final ticks, and guard against deployment without reset.
L10 T4 eccf6e3: 385 changed lines; running total 1,255. Assessment high_risk (item 3); flight integration reviewed separately.
L11 Final review granted for eccf6e3, approved and acknowledged. All five specs passed. Advisory follow-ups only: verify medal writes after close and test save failures, retain a hangar-swap regression, consolidate combat classification and document the delayed crash debrief.
