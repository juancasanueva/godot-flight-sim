# Five offline Bay airports
Branch: feat/bay-airports. Delivery: ask-on-risk, ~1,450 authored lines forecast across five work units; no publishing without approval.
Runner: isolated XDG_DATA_HOME; godot --headless --path . -s tests/<name>.gd, plus terrain data checks and visual inspection.

## Specs
S1. “Can we get airport data from some source like the Atlas game? and detail the airports in our local map? with runways, buildings, planes, etc” — accepted scope: KSFO improvements, Oakland KOAK, NAS Alameda KNGZ reactivated for the game, Half Moon Bay KHAF and San Carlos KSQL. Real projected runway data for active fields; artistic reconstruction for Alameda. Bundle all assets offline.
S2. “Landable runways with accurate markings and numbers.” “Taxiways, signs and night lighting.” Check geometry, endpoints, markings, lighting, southern airport coverage and vegetation clearance. Assumption: use the existing 4 m arcade airport datum.
S3. “Textured terminals, control towers and hangars.” “Parked aircraft, jet bridges and service vehicles.” “Aircraft taxiing, taking off and landing.” “Military aircraft at Alameda.” “Distance-based loading to preserve performance.” Check representative scenery, traffic and range behavior per airport. Adapt to local field type.
S4. “New selectable departure locations.” Check map launch, flight bounds, retry, takeoff and landing, retain existing starts.

## Tasks
- T1 S1 inline shared runway and apron catalog, sources and tests — active.
- T2 S1,S2 delegated parallel terrain, southern extension and regional clearance — pending.
- T3 S2 inline pavement, lights, signs and markings across five sites — pending.
- T4 S3 delegated parallel airport-specific infrastructure, aircraft and traffic — pending.
- T5 S2,S4 delegated parallel landings, flight bounds, map and starts — pending.

## Log
L1. “Is this area in Oakland an airport? Can we get airport data from some source like the Atlas game? and detail the airports in our local map? with runways, buildings, planes, etc”
L2. “yes” to “Shall we implement all five airports?” FAA-derived runway data via AirNav, existing projected SFO geometry, Alameda historic imagery. T2/T4/T5 have independent multi-file edit surfaces after T1. Parent owns catalog, field integration, git, final checks.
