# Paris landmark clearances, ambient fires and storm horizon
Branch: feat/paris at 00b6607. Local work units; ask-on-risk, ~320 authored lines excluding generated packs.
Runner: godot --headless --path . -s tests/<case>.gd; Vulkan via --display-driver wayland for visual checks.

## Specs
S1. “Notre dame has a building just in fromt, almost on top of it.” Check shipped geometry and collision at the façade and future bake.
S2. “Also, remove the fires in PAris.” Check Paris launches without ambient wildfires; retain other cities.
S3. “Also when we have thunderstorms the horizons are not blending correctly.” Check rendered storm transitions, including Paris day and night, without changing cloud coverage.
S4. “Also the Obelist needs a 3d model with blender. Now its a building.” Check a Blender model at Place de la Concorde and removal of the placeholder.

## Tasks
T1 S2 inline (small Paris initialization change) — complete c871a55; paris_flight, wildfires, nyc_flight. Risk: none.
T2 S1 S4 delegated (parallel independent Blender and terrain work) — complete 5e6f0f5; paris_landmarks and paris_terrain. Risk: none.
T3 S3 delegated (parallel independent sky rendering work) — complete 2cbbf3e; storm_cells, weather, fronts, immersion, sky_live. Risk: item 3 (shared sky rendering across cities).

## Log
L1 Notre dame has a building just in fromt, almost on top of it. Also, remove the fires in PAris. Also when we have thunderstorms the horizons are not blending correctly. Also the Obelist needs a 3d model with blender. Now its a building.
L2 Survey uses centroid distance; the 25 m façade slab lies 66.2 m from a 63 m clearance. Concorde has a 34 m placeholder. Preserve the rest of the two offline packs and all unrelated city scenery.
L3 T1: Paris flight failed on the ambient fire assertion before clearing fire_sites; paris_flight, wildfires and nyc_flight then passed (headless, isolated data). Four authored changes. Native assessment: medium, under_budget, pending boundary 00b6607.
L4 T2: Blender MCP exported a tapered, capped Luxor obelisk. Removed three records; 1,022 other districts unchanged. RED → GREEN paris_landmarks and paris_terrain; rendered landmark and full-flight probes passed. Independent forecourt hits 52 → 0, obelisk clear above 29 m. Native assessment: medium, under_budget. 103 cumulative authored changes.
L5 T3: Day/night Vulkan storm_cells RED → GREEN. Camera mist was out of sync; rain and cloud layers swapped at the far plane. Native far-edge sampling avoids sea reflections in the existing fair-night test. Independent Paris at 1,550 m: luminance step 0.0180 → 0.0047 at 09:00 and 0.0081 → 0.0008 at 22:00. No change in cloud amounts across 18 frames. Full-resolution sky in high storms may add GPU work; not benchmarked. All 12 headless suite cases passed and independent checks met S1–S4.
L6 Native assessment: high (shared renderer, item 3); 174 authored changes before log. Consent granted.
L7 Review of 00b6607..2cbbf3e approved and acknowledged. Three non-blocking follow-ups: derive carving coordinates from the shaft profile, probe taper width at two heights, and measure shorter horizon spans for local seams. No required fixes. 174 authored changes plus this log.
