# Carrier operations outside the Golden Gate
Branch: feat/carrier · ask-on-risk publication · forecast ~1,300 authored lines in coherent local commits, no publish.
Runner: Blender MCP in isolated offline Blender, Godot 4.8 headless scripts and Vulkan visual checks.

## Specs
S1 “A detailed carrier operating outside San Francisco Bay.” Verify location and inspect deck, island, hull and approach in Godot. “I have a 3d model of the carrier here /home/juancasanueva/Downloads/uss_enterprise_cvn-65_aircraft_carrier.glb” Verify this model in Godot.
S2 “Animated flight deck crew.” Verify motion on the deck and when paused.
S3 “Catapult launches and arrested landings.” Verify restraint, release, wire contact and unsafe approach in gameplay.
S4 “Moving elevators and parked naval aircraft.” Check platforms and occupants at multiple heights.
S5 “Use blender MCP to create the models with a lot of details so that they match the aircraft model details.” Inspect models in engine and retain sources.

Assumptions: a fictional flattop on station in open Pacific water, centered at (-7800,0,3500), bow north (-Z), deck y=20. All jets can play the arcade routes. Use the chart, existing throttle controls and optional approach assist. No external assets required.

## Tasks
T1 S1,S4,S5 · delegated (parallel ship art) + inline Enterprise fit · complete · e7386f2 (ship), f88dd25 (Enterprise)
T2 S2,S4,S5 · delegated (parallel air wing and crew art) · complete · 26cc0b7
T3 S3 · delegated (parallel standalone deck dynamics) · complete · 4f88360
T4 S1–S5 · inline integration, deck animation, flight, chart, docs and verification · complete · 73ec757 (deck), 578c02d (flight)
## Log
L1 lets implement the next big feature:
### Aircraft carrier
- A detailed carrier operating outside San Francisco Bay.
- Animated flight deck crew.
- Catapult launches and arrested landings.
- Moving elevators and parked naval aircraft.   Use blender MCP to create the models with a lot of details so that they match the aircraft model details.
L2 2026-12-17: Independent Blender ship, deck kit and Godot physics units share only local dimensions. Parent owns all integration and git. Keep original GLBs and SFO flow intact.
L3 2026-12-17: I have a 3d model of the carrier here /home/juancasanueva/Downloads/uss_enterprise_cvn-65_aircraft_carrier.glb
L4 Use the supplied Enterprise as preferred local model, preserve the original file and bundled fallback. Update the deck geometry and operations together as required. Blender MCP exported carrier and deck kit; ship art and kit undergo further integrated checks. Standalone deck tests passed.
L5 e7386f2, 26cc0b7, 4f88360 assessed medium under_budget. 1,060 authored lines (GLB, blend, import settings and UID excluded); ship batch kept whole for coherent rebuild. Service GLB byte-identical on isolated rebuild. Ship and kit validated by Blender MCP and Godot import. Unit tests deck and runway green.
L6 f88dd25 medium under_budget. Additional 205 authored lines. Blender MCP processed the local source and retained its painted deck; measured angled rail and approach. Deck tests red then green for both ship profiles. Integration test red: missing map departures.
L7 73ec757 medium under_budget. 1,765 authored lines before this log. T4: map launch/recovery, crew motion and loaded elevators, replay and collisions passed on both models. Vulkan on Enterprise and isolated clean bundled ship. The ship stays on station.
L8 Suite: 77/78 headless passed initially. showflight failed because a listener lacked deck state. Pass rolling as an optional input; showflight and focused deck, flight_deck and carrier scripts passed, including Vulkan repeat. No performance benchmarks. Independent probes matched all 12 original routes, custom starts and replay against 450c6a4. Found launch directors placed at gear height; feet regression red, corrected to deck datum, green. Independent recheck passed for both variants.
L9 Risk: item 3 (shared map departure, controls and replay logic). Integration has its own commit; native review assessment follows. No publishing authorized. Local Enterprise conversion is ignored; the original user file remains unchanged.
L10 578c02d: high (item 3); review granted, approved and acknowledged. All three lenses returned no blockers. Five advisories remain separate follow-ups: two on the below-deck assist prompt, one aft parking position outside the collision outline, redundant importer filtering, and the personal path above before any publication. No push or merge. 1,798 authored lines through 578c02d including log.
