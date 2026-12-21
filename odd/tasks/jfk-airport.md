# New York John F. Kennedy — feat/jfk-airport
Offline JFK scenery. Baseline 0f54745, ask-on-risk, estimated 1,000 authored lines plus generated data.
Test with Godot 4.8 headless checks and Wayland renders.

## Specs
S1. “now lets do the same for JFK in New York” — match the CDG upgrade: original Blender terminals, mapped taxiways and aprons, boarding gates, parked aircraft, moving traffic, night lighting and connected access roads. Retain the playable runways. Check survey positions, traffic and terrain in the game. Scope: JFK, offline scenery, no live data.

## Tasks
- T1 S1 delegated parallel — original Blender architecture and contact bounds, independent model generator; complete 1decd96 (medium, under_budget).
- T2 S1 delegated parallel — JFK survey pavement, taxi guidance and stand layout generator, independent of model construction; complete bf00c00 (high, review granted and acknowledged).
- T3 S1 inline — integrate layout, aircraft, lights, grading, contact, roads and checks after both assets; complete 2749dd1 with correction 5ff92f8 (high, review granted and acknowledged).

## Log
L1. now lets do the same for JFK in New York
L2. 2026-12-21 “yes” to anonymous public OpenStreetMap JFK downloads. Four local XML extracts. Existing JFK uses a generic 14-stand ramp. Use its ramp as chart and model origin. T1 and T2 author separate assets, with final stand bake against T1 bounds at integration. Shared CDG code requires regression checks.
L3. T1 absent → 15 Blender meshes, 63 contact boxes; Python survey alignment checks passed. 379 authored lines. Risk: none.
L4. T2 absent → 250 taxi paths, 20 aprons, 152 parked jets, 64 passenger bridges. Placement and shoreline checks passed. CDG fixture unchanged. Risk item 3: shared apron bake helper.
L5. T3 RED: tests/nyc_airports.gd and tests/jfk_clearance.gd failed on the stock terminal, lighting, boarding bridges, grading and collisions. Risk item 3: reuse mapped pavement, stands and clearance with CDG.
L6. T1–T2 review approved and acknowledged. 792 authored lines cumulative. Keep the CDG moves and their JFK callers in one integration commit so both cities stay runnable.
L7. T3 GREEN: nyc_airports, jfk_clearance, jfk_alignment, paris_airports, cdg_clearance and nyc_flight passed. Day and dusk renders checked; no hidden road samples on three approaches. Independent S1 checks passed: four runways, 63 contacts, 64 bridges, 152 parked jets, 1,741 lights and connected access. Ten simulated minutes: minimum moving separation 170 m, parked clearance 135 m.
L8. Headless suite 208/209: hornet.gd:112 failed with shared saves on both 0f54745 and JFK; both passed with fresh saves. Flyby and performance checks excluded per suite instructions.
L9. The shared mask baker changed CDG's chart failure message. Restored the caller-specific diagnostic. tests/cdg_bake_command.py failed on all three invalid inputs before the fix and passed afterward: exit 1, exact diagnostic, existing mask intact. Compared both commands with their earlier output; only backtrace locations differ. CDG's rebuilt mask matches byte for byte. Paris/NYC airport and clearance checks passed again.
L10. T3 corrected review approved and acknowledged, no blockers. Risk: item 3 (CDG shared behavior). 1,629 authored changed lines through 5ff92f8 including moves, excluding generated assets and metadata. Local branch only; no publication requested.
