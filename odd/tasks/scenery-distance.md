# Adjustable scenery draw distance
Branch feat/scenery-distance from 11f687b. Local work units, ask-on-risk, forecast ~550 changed lines.
Runner: godot --headless --path . -s tests/<script>.gd with isolated preferences and local data; check rendered imagery on Forward+.

## Specs
S1. “in the settings, I want to add a setting to set the distance to load the building, tree, hi-res textures. So that we can have it as now, or load items that are further away. Do you understant what I mean?” F2 → Flight & graphics → “Scenery draw distance” independent of graphics quality. “Normal (default)” current, “Extended” 1.5×, “Far” 2×, “Extreme” 3×. Check defaults, apply, cancel, saved settings and preset independence.
S2. “It would apply to both offline and online scenery, including roads, traffic and nighttime lighting.” Check actual loading windows, texture capacity, switching down and unchanged Normal. Preserve offline and cache-only modes.

## Tasks
- T1 S1/S2 — delegated, complete, 095b293: offline aerial pages and shader capacity (parallel independent surface).
- T2 S1/S2 — delegated, complete, be06082: streamed detail windows and traffic (parallel independent surface).
- T3 S1/S2 — inline, complete, 2057822: F2, Bay integration, offline geometry and docs; verify all. Risk items 3/4: shared settings, residency and asynchronous publication.

## Log
L1. in the settings, I want to add a setting to set the distance to load the building, tree, hi-res textures. So that we can have it as now, or load items that are further away. Do you understant what I mean?
L2. 2026-12-19: “yes” to the four levels and scope in S1–S2. No publication requested.
L3. T1 RED: page update rejected a distance argument. GREEN: page_distance passed headless, Forward+ and compatibility including far samples and shrink. Experimental separate render thread showed shutdown errors also in a minimal baseline. Risk: item 4 (render-thread copy/lifetime).
L4. T2 RED → GREEN: world_distance, then world_source and world_boundaries passed. Risk: items 3/4 (shared source, asynchronous tile publication).
L5. T3 RED: missing settings row and unchanged offline radius. GREEN: settings (headless and Forward+), offline_region, sky_live, and the 23-script local headless scenery suite passed. Used isolated settings; no remote tile requests. Risk: items 3/4 (shared settings and residency). Independent verification pending.
L6. Independent verification met S1 and S2: Normal request ordering matches baseline; checked 192 streamed alignments, 343 offline centers, cache-only, eviction and UI interactions. Folded probes into tests/{settings,page_distance,world_distance}.gd. These passed headless and settings/page_distance passed on Forward+ after integration. git diff --check clean. No CLI changes. Rollback: revert T3 for the setting and Bay wiring, then T2 or T1 independently for stream or page support.
L7. T1 committed 095b293, 355 authored changed lines cumulative. Assessment high (item 4), consent pending for 5 files. T2/T3 staged for later local units.
L8. T1 user chose 1. Review approved with four informational findings; acknowledgement consumed. No blockers.
L9. T2 be06082, 239 lines; 594 cumulative. Assessment high (item 4), consent pending for streamed detail review.
L10. T2 user chose 1. Review approved with one informational test warning; acknowledgement consumed. No blockers.
L11. T3 2057822, 249 lines; 843 cumulative. Assessment high (item 3); pending consent on settings and Bay wiring.
L12. T3 user chose 1. Review approved with two informational test warnings; acknowledgement consumed. All three units verified and reviewed locally. No publication. Including this log update: 847 authored changed lines.
