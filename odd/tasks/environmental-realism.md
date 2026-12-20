# Environmental realism
Branch: feat/environmental-realism from 82a63ec. Delivery: ask-on-risk, ~1,100 authored lines in four local work units. No publication requested.
Runner: isolated XDG_DATA_HOME, godot --headless --path . -s tests/<name>.gd and Godot 4.8 Vulkan renders.

## Specs
S1. “Volumetric thunderstorms and lightning.” Upgrade existing storm volumes and strikes; verify active storm and clear sky.
S2. “Dynamic weather fronts.” Check moving localized weather and consistent rain, cloud and light transitions.
S3. “Afterburner heat distortion.” Improve refraction behind the actual engine outlets. Check idle, full power and frozen time.
S4. “Forest fires and smoke columns.” Verify visible forest-grounded fire and smoke. Assumption: scenic, not combat damage.
S5. “Aircraft contrails visible across the sky.” Check sustained trails, fading and no jumps on reset. Assumption: use an altitude band reachable below 5,800 m.

## Tasks
- T1 S3 inline — verified abaf47b (69 changed lines, 620 cumulative, high item 3 shared hangar aperture, granted and acknowledged); existing exhaust shader and its checks, parent owns top-level docs.
- T2 S4 delegated — verified 896e05a (285 changed lines, medium under_budget); independent forest scenery, visual effects and tests.
- T3 S5 delegated — verified fb10b15 (266 changed lines, 551 cumulative, medium under_budget); independent flight trail history, rendering and tests.
- T4 S1,S2 delegated — verified 185c2e5 (411 changed lines, 1031 cumulative, high item 3 shared weather, granted and acknowledged); independent storm volume, weather evolution, lightning and tests.

## Log
L1. Original request:
> lets do this one:
> ## Environmental realism
>
> - Volumetric thunderstorms and lightning.
> - Dynamic weather fronts.
> - Afterburner heat distortion.
> - Forest fires and smoke columns.
> - Aircraft contrails visible across the sky.

L2. Existing two-deck weather, westward rain bands, bolt, engine shimmer and short wing wakes are baselines. Parallel writers for three independent multi-file units with disjoint paths. Preserve existing controls, bounded rendering and replay clocks. Parent owns git and seam verification.

L3. “while you work, run the game” — launched Godot 4.8; player process exited 0. Used private displays for render checks.
L4. RED then GREEN: nozzle, wildfires, contrails, storm_cells. Airflow and nozzle logs matched baseline. Combined Vulkan flight rendered fair and storm with the three fires and active contrails. A separate baseline render captured the same existing sky/ground horizon seam before timing out on shutdown.
L5. Independent probes passed S1, S3, S5; S2 missed front propagation to aircraft and streamed land, S4 froze lighting as well as smoke in photo mode. Fixing those seams; Risk item 3: shared lighting and pose consumers. Living and immersion_flight matched baseline.
L6. Both independent blockers reproduced (five RED assertions in environment_seams). Corrected shared front uniforms and separated fire time from photo controls; original probes and new regressions GREEN, including return to fair, wet night selection, replay and restart. Additional seam files: trim, stream and environment tests. Headless checks passed: airflow, nozzle, rig, storm_cells, weather, fronts, atmosphere, immersion, immersion_flight, living, replay_resume, scene, contrails, wildfires, environment_seams and environment_flight. Private Vulkan renders confirmed refractive wake (same pixels when frozen with TAA disabled), lightning, smoke and distant contrails. Earlier transient shader preload and compositor setup failures cleared on rerun.
L7. Review granted for 82a63ec..abaf47b, approved and acknowledged. Two informational reliability warnings (haze shader, contrails test); no blockers. T4 uses the same front for terrain and aircraft and has separate item 3 review.
L8. Review granted for abaf47b..185c2e5, approved and acknowledged with one informational warning in tests/storm_cells.gd:52–54. All five specs verified. Four feature commits total 1,022 authored changed lines excluding UID sidecars. No push or merge.
