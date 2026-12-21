# San Francisco International — feat/sfo-airport
Base a6a9e60. Local work units, ask-on-risk, ~1,000 authored lines plus generated assets.
Verify with Godot 4.8 headless tests, Blender MCP and Wayland renders.

## Specs
S1. “now lets do the same for the main airport in San Fransico SFO” — match Galeão, JFK and CDG at existing KSFO. Detailed Blender terminal, tower, hangars and garages; mapped taxiways, stands, paint and lights; additional parked aircraft and ground vehicles; connected terminal access. Preserve animated gate transfers, runway operations and independent airfields. Check alignment, clearance, roof overlap, traffic and night rendering.

## Tasks
- T1 S1 delegated parallel — Blender architecture with existing apron anchors, independent of pavement. 58a7d30; checks passed, native review approved and acknowledged.
- T2 S1 delegated parallel — offline pavement and apron data compiler with geometry checks, independent of terminal embellishment. c61ba8d; checks passed, native review approved and acknowledged.
- T3 S1 inline — integrate both assets, airport traffic, lights and access. 14250d4; integration and independent clearance probe GREEN, native review approved and acknowledged.

## Log
L1. now lets do the same for the main airport in San Fransico SFO
L2. 2026-12-21 “yes” to anonymous OpenStreetMap download for SFO. The full request exceeded the API node limit; three subareas yielded 257 taxiway ways, 287 parking-position ways and 18 apron ways. Bay projection uses Golden Gate origin and 7728.73216 m tile width.
L3. T1: baseline roof test RED, GREEN after Blender MCP export. Seven imported groups, 83,592 triangles, clear road portal, no overlapping flat roofs in the geometry check. Godot import and parent roof test passed. 390 authored lines; native assessment high (process boundary), review due. Risk: none.
L4. T2: missing chart RED, baked plan GREEN. Repeatable raster and JSON; parent ran tests/sfo_chart.py successfully. 239 paths, 18 signed positions, 17 additional aircraft poses and 923 taxi lights. Risk: none.
L5. T1 user “1”: review granted, approved with four nonblocking advisories, acknowledgement burned. T2 committed c61ba8d, 361 authored lines (751 running); high process-boundary assessment on the chart builder. Integration remains.
L6. T2 user “1”: review granted, approved with three nonblocking advisories, acknowledgement burned. T3 now integrating both units.
L7. T3: tests/sfo.gd RED without chart, service vehicles, taxi lights, tower, road loop and for 406 ungraded positions. GREEN after integration. Day render exposed old scenery in the north bays: added RED obstruction checks, excluded those apron shoulders from regional scenery and confirmed GREEN. Grading changed 3,969 low dry samples only; repeat changed zero. Rendered overview, west portal, north ramp and night view on Wayland. The 219 headless tests passed, with an exit leak warning in showflight.gd; benchmarks flyby and performance outside this suite. Risk: item 3 (shared Bay near_cell scenery exclusion and field lighting must preserve other sites).
L8. Independent check found 15.9 m of jet penetration into the International north hall; probe and new regression RED. Vacated static gate 1, preserved active gates 3 and 7. Seven focused tests GREEN (SFO, stands, apron, ramp fleet, runway traffic, freeway clearance and airfield integration). Recheck of actual GLB: no aircraft or lane intrusions; independent S1 met. 54 gate aircraft plus 17 remote.
L9. T3 user “1”: granted. Assessment escalated for shared behavior (item 3); approved with five nonblocking advisories, acknowledgement burned. T3 added 329 authored changes (1,080 through implementation). S1 complete locally. No remote delivery requested.
