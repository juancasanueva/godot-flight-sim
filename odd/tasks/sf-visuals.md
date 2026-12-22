# San Francisco visual overhaul

Objective: raise the San Francisco Bay map to the level of the other overhauled cities. Branch `feat/sf-visuals`, base `925100b`, delivery ask-on-risk (nothing is pushed without a request).
Tests: `godot --headless --path . -s tests/<name>.gd`. Heavy jobs run one at a time under a 7 GB memory cap.

## Specs

- S1. "lets improve the San Francisco map... in visuals, models, textures, all you can think of. Make it stunning!"
- S2. (assumption) The terrain, airports, carrier, missions and other cities keep their behaviour; shared code stays compatible.
- S3. (assumption) Open data only, from the sources already approved: OpenFreeMap / OpenStreetMap and local imagery. No network at runtime.
- S4. (assumption) Every visible building and landmark is solid, and nothing invisible is.
- S5. (assumption) Frame cost stays close to the baseline recorded in L2.

## Tasks

- [x] T1. (S1-S5) City: current survey of the whole Bay, San Francisco building styles, bay windows, roofs, skyline and distant blocks. Inline.
- [x] T2. (S1-S5) Landmarks: Blender kits for the skyline, monuments, stadiums, the Golden Gate Bridge and the East Bay. Inline.
- [x] T3. (S1, S2) Waterfront: exact shoreline, sea walls and piers in the port. Inline.
- [x] T4. (S1) Life: cable cars, streetcars, trains, street trees and palms. Inline.
- [x] T5. (S2, S5) Full suite, performance comparison and documentation. Inline.

## Log

- L1. "lets improve the San Francisco map... in visuals, models, textures, all you can think of. Make it stunning!" (2026-12-22)
- L2. Baseline GPU at 1600x900, ms: gate 11.8, gatelow 15.0, fidi 17.1, soma 16.3, ferry 15.3, wharf 15.1, alcatraz 10.4, alamo 22.4, civic 20.8, lombard 20.1, mission 21.6, ggpark 23.7, bayb 11.9, palace 18.3, oakland 13.5, wide 15.6, dusk 16.3, night 14.9.
- L3. The capture script used for the New York overhaul let the chase camera lift the streaming focus to 3 km. Measured correctly, New York is at 20.6 (midtown), 22.3 (Times Square) and 21.5 ms (Central Park), not the 16-18 ms reported then.
- L4. OpenFreeMap build 20261220: 560 zoom-14 tiles, 686,375 footprints. Heights are surveyed in San Francisco and mostly the 5 m default elsewhere, so those need an estimate.
- L5. T1 done inline. 625,335 buildings in 1,142 cells; `tests/sf_city.gd` and 20 related tests pass. The shared New York survey was made parametric; rebaking New York gives byte-identical packs. GPU against L2: residential views +2 to +4 ms (alamo 24.8, mission 26.2), downtown +2, others unchanged.
- L6. T2 done inline. 66 models in three kits plus a new Golden Gate Bridge; 625,038 buildings after clearing the plots. `tests/sf_landmarks.gd` was seen failing before the kits were mounted. It and 22 related tests pass, including `gun_world`.
- L7. Native review of the branch after T2 was due (high, from `payload.sh`) but the provider refused to start: `lens_context_budget_exceeded`. Nothing was reviewed.
- L8. T3 done inline. The port edge comes from the map tiles (365 coastal and 224 lake districts, 13,663 moored boats); `tests/sf_shore.gd` covers piers, water, lakes and open coasts. Two traps: the headless renderer returns the texture's own image, so the relief must be copied before levelling; and every other city extends `bay.gd`, so a new constant there must not reuse a name they define (`Geo` did), and San Francisco's own data loads only with its landscape.
- L9. T4 done inline. 182 trains on 409 km of mapped track, five regattas, sea lions and 866 date palms; `tests/sf_life.gd` checks that each stays on its track, on water or on land, and that the clock alone decides every pose. Bright bare ground behind the sea walls is now concrete.
- L10. T4 commit `fadb4fa`: assessed high (one kit name in `payload.sh`), review due; the consent question is with the user.
- L11. GPU after T4, before tuning: residential views +4 to +6 ms over L2. Profiling showed crowns were more than half of the shadow geometry, because each cell picked one level of detail. Stands are now split into nine plots.
- L12. The comparison views showed white halos: a wall sliver with no height divided by zero, and the bloom spread the NaN. A drifting camera saw it in 71 of 90 frames at the Palace of Fine Arts before the guard in `facades.gdshader` and in none after. New York and Paris share the formula and got the same guard. No headless test can catch this: it needs rendered frames.
- L13. T5 done inline. All 240 tests ran: 238 pass; `flyby` and `performance` need a GPU display. The one real failure was `mission_combat`: surveyed buildings hid the four tanks of the ground mission from its start, so they moved to open ground close by. The tank columns of TOTAL WAR were probed along their whole routes and stay clear.
- L14. Final GPU at 1600x900, ms: gate 12.3, gatelow 16.1, fidi 20.3, soma 18.8, ferry 17.3, wharf 17.2, alcatraz 11.6, alamo 24.0, civic 22.8, lombard 23.2, mission 25.1, ggpark 26.0, bayb 12.7, palace 20.4, oakland 14.1, wide 15.6, dusk 17.8, night 16.7. Against L2: open water and the bridge about +1 ms, downtown and residential views +1.5 to +3.5 ms.
- L15. New York and Paris were photographed again after the facade guard and look the same.
- L16. "1" (2026-12-22): the user granted the native review of `04f618e`..`97ca733`. One lens (reliability), approved and acknowledged, with three advisory findings, all three valid. A headless multimesh keeps no transforms, so `tests/sf_life.gd` had checked identity poses and L9 overstated it; the poses are now functions of `life.gd` that the test asks directly. That showed the Sausalito regatta crossing dry land; its course moved into Richardson Bay. `tests/offline_cover.gd` now checks the tree plots, and the grade limiter of `bake.gd` no longer guesses its direction (the baked rails are unchanged).
- L17. "why does the golden gate have a tower next to it? … I dont see that in the picture here …" (2026-12-22): the survey maps the bridge's towers as buildings, and the modelled bridge stands about 30 m from them, so its clear strip cut away only part of each one. A mapped leg stayed beside both towers, and the Bay Bridge's eastern tower had a whole double 140 m away. All mapped parts of 20 m or more standing over open water were checked: no others. The three places are now reserved in `reserves.gd`, 23 parts are gone (625,015 left), and `tests/sf_landmarks.gd` fails on the old survey at all three towers and passes on the new one.
