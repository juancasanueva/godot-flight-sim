# Paris Charles de Gaulle — feat/cdg-airport
Offline airport scenery. Baseline 4c0dfd5, ask-on-risk, estimate 1,200 authored lines plus generated data.
Test with Godot 4.8 headless scripts and rendered checks.

## Specs
S1. “I want to add much more details the the main airports of the cities. Lets start with CDG in Paris. I want it to have the same details as this https://planelive.com/?airport=CDG#view=14.82/49.0041/2.56762/-12.7/58” Use the reference for visual detail: recognizable architecture, paved aircraft routes, gate detail, lights and activity. Preserve four runways and playable traffic. Scope is CDG, not live flight tracking.

## Tasks
- T1 S1 delegated parallel — original terminal and tower kit, independent Blender asset; complete 57a82ff (medium, under_budget).
- T2 S1 delegated parallel — grade the footprint and suppress old scenery; independent survey layer; complete dec0bfc (medium, under_budget).
- T3 S1 inline — mapped aprons, taxiways, gate stands, traffic and integrated checks; verified afff246 (high, review unavailable).

## Log
L1. I want to add much more details the the main airports of the cities. Lets start with CDG in Paris. I want it to have the same details as this https://planelive.com/?airport=CDG#view=14.82/49.0041/2.56762/-12.7/58
L2. 2026-12-21 “yes” to anonymous public OpenStreetMap, OpenFreeMap and IGN downloads. Inspected PlaneLive; use original art and public survey coordinates, no PlaneLive assets. 7 OSM XML map extracts in temporary storage. Baseline uses one generic row, 16 aircraft and a rectangular ramp. Parallel units have disjoint files and each needs its own build and tests.
L3. T1 absent → imported 29 meshes; 576 bounds verified. 344 authored lines. Risk: none.
L4. T2 clearance and contact tests red → green. Grading checked at 108,054 points. 584 authored lines cumulative. Risk: none.
L5. T3 baseline failed all five CDG checks. Replaced the generic layout with 36 aprons, 749 surveyed taxiways and two simulation returns. A first render exposed texture bleed; switched to vector paint. Verified ground plan, T1, T2, gates and lights on Wayland.
L6. 208/208 README headless checks passed (flyby and performance excluded; showflight warned of leaked instances). Runway wear pixel checks passed on all 36 runways. Independent S1 probe: all 201 parked jet centres and 2,055 taxi samples on pavement; 135.5 m minimum sampled separation; nine non-CDG fields unchanged. Corrected probe setup and used Wayland for real MultiMesh transforms. Integrated checks passed headless and rendered.
L7. Risk: item 3 (shared airfield factories, traffic and pavement). T3 implementation verified; native assessment high_risk. Keep the mapped layout and its runtime in one slice to avoid a missing-data intermediate commit. About 1,030 authored lines total.
L8. Native review preflight refused lens_context_budget_exceeded before consent. No review authority or receipt. The committed range needs smaller review candidates; no history rewrite or publishing performed.
