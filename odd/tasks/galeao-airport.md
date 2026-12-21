# Rio de Janeiro–Galeão — feat/galeao-airport
Offline SBGL upgrade. Base b020679; ask-on-risk, ~900 authored lines plus generated data.
Test with Godot 4.8 headless checks and Wayland renders.

## Specs
S1. “now lets do the same for the main airport in Rio de Janeiro” — match JFK and CDG at Galeão, with Blender terminals, control tower, hangars, mapped taxiways and aprons, gate markings, passenger bridges, parked and moving aircraft, lights and connected access roads. Check roof separation, terrain and traffic in Godot; keep offline play and the other Rio airports.

## Tasks
- T1 S1 delegated parallel — original Blender architecture and contact boxes independent of pavement; complete 0c89e43 (medium, under_budget).
- T2 S1 delegated parallel — independent OSM ground-plan compiler and checks, final bake against T1 bounds; complete 6e77bf5 (high, approved and acknowledged).
- T3 S1 inline — connect both assets, grade terrain, test scenery, roads and lights; complete ccdcafc (high, approved and acknowledged).

## Log
L1. now lets do the same for the main airport in Rio de Janeiro
L2. 2026-12-21 “yes” to anonymous OpenStreetMap download for Galeão. One XML extract (-43.270,-22.834,-43.212,-22.787). Keep SBGL ramp origin and runway circuits. Parking lead-ins run both directions (stands 1 and 22).
L3. T1 absent → Blender MCP exported 8 meshes and 93 bounds. 30,316 terminal triangles: no above-grade same-facing overlap. Godot roof check passed. Risk: none. 322 authored lines.
L4. T2 missing chart → 450 taxi paths, 27 aprons, 166 lead-ins, 139 signs, 65 parked jets, 30 bridges and 1,278 lights. Geometry and survey checks passed; 554 authored lines cumulative. Risk: none. T1 and T2 review granted, approved and acknowledged.
L5. T3 RED: generic SBGL failed 10 checks; 45 missing structure samples, 78 duplicates, 2,847 uneven taxi points, 17 detached bridges. GREEN: mapped terrain, lights and 30 bridge anchors pass; 4 day/night Vulkan views and 1,779,197 road samples over 21 districts checked. Use Vulkan for texture readback: the headless dummy retained the pre-update image.
L6. Risk: item 3 (JFK mask command and terrain contact). Headless suite 212/212 excluding flyby and performance; three added verifier probes passed separately (traffic, roof, access). Independent verification confirmed 4,100 ground samples and both avenues connected. Restored JFK decoder/usage diagnostics after differential failure; same stdout, stderr, status and mask bytes as b020679. Corrected command regression and SBGL mask rebake passed. T3 ~506 authored lines including durable probes; kept verification alongside the behavior, ~1,060 total excluding generated files and log.
L7. 2026-12-21 “1” granted review of the integration. Readability and reliability approved; acknowledgement consumed. Three non-blocking advisories concern the scope of roof, approach and traffic tests. Local only; no push or merge requested.
