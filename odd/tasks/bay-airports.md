# Five offline Bay airports
Branch: feat/bay-airports. Delivery: ask-on-risk, ~1,450 authored lines forecast across five work units; no publishing without approval.
Runner: isolated XDG_DATA_HOME; godot --headless --path . -s tests/<name>.gd, plus terrain data checks and visual inspection.

## Specs
S1. “Can we get airport data from some source like the Atlas game? and detail the airports in our local map? with runways, buildings, planes, etc” — accepted scope: KSFO improvements, Oakland KOAK, NAS Alameda KNGZ reactivated for the game, Half Moon Bay KHAF and San Carlos KSQL. Real projected runway data for active fields; artistic reconstruction for Alameda. Bundle all assets offline.
S2. “Landable runways with accurate markings and numbers.” “Taxiways, signs and night lighting.” Check geometry, endpoints, markings, lighting, southern airport coverage and vegetation clearance. Assumption: use the existing 4 m arcade airport datum.
S3. “Textured terminals, control towers and hangars.” “Parked aircraft, jet bridges and service vehicles.” “Aircraft taxiing, taking off and landing.” “Military aircraft at Alameda.” “Distance-based loading to preserve performance.” Check representative scenery, traffic and range behavior per airport. Adapt to local field type.
S4. “New selectable departure locations.” Check map launch, flight bounds, retry, takeoff and landing, retain existing starts.

## Tasks
- T1 S1 inline shared runway and apron catalog, sources and tests — complete ccd0377.
- T2 S1,S2 delegated parallel terrain, southern extension and regional clearance — complete 24e44af.
- T3 S2 inline pavement, lights, signs and markings across five sites — complete d5a2432.
- T4 S3 delegated parallel airport-specific infrastructure, aircraft and traffic — complete 11bf10c.
- T5 S2,S4 delegated parallel landings, flight bounds, map and starts — complete 6944b23.

## Log
L1. “Is this area in Oakland an airport? Can we get airport data from some source like the Atlas game? and detail the airports in our local map? with runways, buildings, planes, etc”
L2. “yes” to “Shall we implement all five airports?” FAA-derived runway data via AirNav, existing projected SFO geometry, Alameda historic imagery. T2/T4/T5 have independent multi-file edit surfaces after T1. Parent owns catalog, field integration, git, final checks.
L3. T1 RED missing sites, GREEN tests/airfield_sites.gd eight lengths; 84 lines, medium under_budget. T2–T5 start against ccd0377; shared catalog owns all thresholds and ramps.
L4. T4 RED missing activity script → GREEN tests/airfield_life.gd (repeated by parent), 470 lines including four campus variants and tests, medium under_budget. T2/T3/T5 share field detection, terrain sampling and landing behavior (risk item 3). Integration RED missing fields and details → GREEN. Vulkan survey caught rectangular southern margins; added end-cap coverage test (RED → GREEN) and masked chart margins.
L5. T2 1,666 failing terrain samples → zero; T5 map selection RED → flight GREEN. Seven focused airfield scripts pass including verifier probes. 33 earlier Godot regressions and offline_airfield_guard.py passed; 8 baseline comparisons matched ede43b4. Separate verification: S1–S4 met; 1,224 runway samples, 13,275 trees across 20 cells, eight regional starts, and 16 original starts checked. Final Vulkan inspection: map, departure, four airports and night approach rendered without script or shader errors. Re-run local tests with an isolated XDG_DATA_HOME. Artwork approximates airport layouts; southern margins are synthetic, not additional aerial coverage.
L6. T2 24e44af: 439 changed lines, 993 cumulative including docs and generated UIDs, risk item 3 shared sample behavior. Assessment high_risk from ede43b4; pending native consent. Remaining work: commit T3 field, pavement, asphalt, sky/immersion/presentation, airport README and pavement test together; T5 flight, README and flight/integration tests. Do not publish.
L7. T2 review through 24e44af granted and approved; acknowledgement consumed. Four informational findings, no blocking correction. T3 risk item 3: SFO and regional fields share pavement, contact indices and rain presentation.
L8. T3 d5a2432: 365 changed lines (1,358 cumulative including UIDs); high_risk from 24e44af. Awaiting native consent. T5 staged and verified, not published.
L9. T3 d5a2432 granted and approved; acknowledgement consumed. Two warnings and one suggestion were informational. T5 risk item 3: airport choices share the flight map with the mission planner and use existing approach and landing logic. T5 tests cover keyboard, joystick, mouse, retry, SFO scoring and manual touchdown.
L10. T5 6944b23: 450 changed lines (1,808 cumulative including UIDs); high_risk from d5a2432. Feature implemented and verified locally. Pending native consent for flight integration only. No publishing authorized.
L11. T5 6944b23 granted and approved; acknowledgement consumed. Two warnings and one suggestion were informational. All five work units are verified locally (1,793 authored changed lines through T5, excluding generated UIDs). No outstanding blocking corrections. Publication remains a separate decision.
