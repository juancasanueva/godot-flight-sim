# Distant haze and greener flight scenery
feat/paris from dfd7edf; local work units, ask-on-risk, ~190 authored lines.
Godot --headless --path . -s tests/<case>.gd; Wayland/Vulkan for pixel probes.

## Specs
S1. “check the horizons in all the times of day.. maybe we need some fog or horizon haize so that it blends better? the horizon look sharp sometimes.” Check a full 24-hour sweep and transitions in clear weather, rain and thunderstorms. Preserve cloud coverage and nearby clarity.
S2. “Also, add much more trees in all the green areas” Check increased green coverage in Paris and shared greenery, retaining road, water, building, field and airport exclusions.

## Tasks
T1 S2 inline (localized canopy tuning below 100 lines) — 885c6d8 verified, review granted and approved. Test world_canopy, paris_terrain, offline_cover and shared tree paths. Risk: item 3 (shared vegetation).
T2 S1 inline (no second large writing unit; delegate long render sweeps) — 8706fae verified, review granted and approved. Test actual land edge and sky, across lighting conditions. Risk: item 3 (shared renderer).

## Log
L1 check the horizons in all the times of day.. maybe we need some fog or horizon haize so that it blends better? the horizon look sharp sometimes. Also, add much more trees in all the green areas
L2 The Paris survey ends 25.75 km from center; existing sky tests inspect the 60 km far plane. Check both. Keep tree candidates and the per-tile cap, changing acceptance and medium-distance thinning rather than moving trees into exclusions.
L3 T1 RED: sparse image-only, mapped, muted-green and distance probes. GREEN world_canopy, offline_cover and paris_terrain. Champ de Mars cell 254 → 766, Tuileries 361 → 852 trees. No change to candidate points, masks, or cap.
L4 S1 baseline: 246 rendered frames, all 24 hours and 11 transition times in three weather modes looking east/west at 1,050 m, plus high flight. Largest 4 px brightness step .405 at 06:00 on Paris's 25.75 km edge; sky far edge under .006 there. Target the land-water mismatch, not global visibility.
L5 S1 RED: .443 land-edge jump in the focused render; after distance haze, a second discontinuity appeared aloft (cloud grain jumped .027). Moved overlapping cloud rays to the same pass, retaining the half-resolution sky between decks for upward rays. Test adjacent rows at the projected edge to separate a resolution switch from natural brightness variation.
L6 GREEN: tests/horizon.gd (Wayland/Vulkan), 14 headless checks plus storm_cells, sky_live, environment_seams on Vulkan, headless editor import and git diff --check. Final 246-frame repeat: 210/210 lower views improved over baseline, maximum terrain step <.010; all 24 upper clear/rain grain discontinuities reduced, storms unchanged. No new cloud coverage tuning. No CLI contract changed.
L7 Independent probes: S2 met; denser Paris and NYC greenery, no incursions in sampled masks. Added a shipped Champ de Mars probe. S1 improved 84 south views but initially changed grain abruptly during climbs. Reproduced at three deck boundaries, replaced altitude switching with a directional blend, compensated for overlapping opacity. Added south and climb probes. Vulkan horizon, storm_cells and independent crossing recheck passed, grain deltas below .00004. Shared risk item 3.
L8 T1 885c6d8: 50 authored lines including tests and docs. Assessment high (shared paths), awaiting consent for the vegetation review. T2 staged separately.
L9 T1 review granted, approved and acknowledged, two non-blocking suggestions. T2 independent verification passed after the climb correction.
L10 T2 8706fae: 213 authored lines plus two generated UID lines; 263 authored lines for T1 and T2 combined. Assessment high (shared paths), horizon review consent pending.
L11 T2 review granted, approved and acknowledged. Non-blocking test follow-ups: check for blank cloud samples, probe near rain streak ordering separately, and derive the grain sample count from the range. Both work units complete locally. No publication.
