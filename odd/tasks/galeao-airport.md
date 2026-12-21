# Rio de Janeiro–Galeão — feat/galeao-airport
Offline SBGL upgrade. Base b020679; ask-on-risk, ~900 authored lines plus generated data.
Test with Godot 4.8 headless checks and Wayland renders.

## Specs
S1. “now lets do the same for the main airport in Rio de Janeiro” — match JFK and CDG at Galeão, with Blender terminals, control tower, hangars, mapped taxiways and aprons, gate markings, passenger bridges, parked and moving aircraft, lights and connected access roads. Check roof separation, terrain and traffic in Godot; keep offline play and the other Rio airports.

## Tasks
- T1 S1 delegated parallel — original Blender architecture and contact boxes independent of pavement; complete 0c89e43 (medium, under_budget).
- T2 S1 delegated parallel — independent OSM ground-plan compiler and checks, final bake against T1 bounds; in progress.
- T3 S1 inline — connect both assets, grade terrain, test scenery, roads and lights; pending.

## Log
L1. now lets do the same for the main airport in Rio de Janeiro
L2. 2026-12-21 “yes” to anonymous OpenStreetMap download for Galeão. One XML extract (-43.270,-22.834,-43.212,-22.787). Keep SBGL ramp origin and runway circuits. Parking lead-ins run both directions (stands 1 and 22).
L3. T1 absent → Blender MCP exported 8 meshes and 93 bounds. 30,316 terminal triangles: no above-grade same-facing overlap. Godot roof check passed. Risk: none. 322 authored lines.
