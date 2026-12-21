# New York John F. Kennedy — feat/jfk-airport
Offline JFK scenery. Baseline 0f54745, ask-on-risk, estimated 1,000 authored lines plus generated data.
Test with Godot 4.8 headless checks and Wayland renders.

## Specs
S1. “now lets do the same for JFK in New York” — match the CDG upgrade: original Blender terminals, mapped taxiways and aprons, boarding gates, parked aircraft, moving traffic, night lighting and connected access roads. Retain the playable runways. Check survey positions, traffic and terrain in the game. Scope: JFK, offline scenery, no live data.

## Tasks
- T1 S1 delegated parallel — original Blender architecture and contact bounds, independent model generator; in progress.
- T2 S1 delegated parallel — JFK survey pavement, taxi guidance and stand layout generator, independent of model construction; in progress.
- T3 S1 inline — integrate layout, aircraft, lights, grading, contact, roads and checks after both assets; pending.

## Log
L1. now lets do the same for JFK in New York
L2. 2026-12-21 “yes” to anonymous public OpenStreetMap JFK downloads. Four local XML extracts. Existing JFK uses a generic 14-stand ramp. Use its ramp as chart and model origin. T1 and T2 author separate assets, with final stand bake against T1 bounds at integration. Shared CDG code requires regression checks.
