# San Francisco visual fidelity — improve the playable Godot world
Branch feat/bay-flight, ask-on-risk, ~1500 authored lines forecast. Godot 4.8 headless checks plus Vulkan frames and Blender asset checks.
## Specs
S1. "look at this https://github.com/diegocp01/experiments_and_benchmarks/tree/main/jet-gpt-6.3-astra-ultra  I waant something with this cuality." Compare the aircraft, light and scenery in gameplay. Reference also includes the attached image.png with elevated, oblique aircraft framing over soft layered clouds.
S2. "real buildings with very nice 3d models" Verify georeferenced footprints and detailed skyline in the existing city.
S3. "better terrain textures" and "look at this terrain detai https://github.com/felixpy/tailfin" Verify improvement in the San Francisco flight area.
S4. "better F16 model, etc" Inspect original, unarmed Blender MCP exterior in flight.
## Tasks
- T1 S2 — delegated verified, real buildings, skyline and collision; 2cf8b7a, 091d915.
- T2 S3 — delegated verified, sharper terrain and surface detail; c49328a.
- T3 S4 — delegated verified, modeled and textured aircraft; ef301b1.
- T4 S1 — inline verified, light, cloud and framing pass, integration and visual verification; 58596ec.
## Log
L1. look at this https://github.com/diegocp01/experiments_and_benchmarks/tree/main/jet-gpt-6.3-astra-ultra  I waant something with this cuality. That is, real buildings with very nice 3d models, better terrain textures, better F16 model, etc
L2. Image-only follow-up: image.png. Treat the cloud depth, aircraft detailing and camera composition as direction; preserve San Francisco, the F-16 and free flight.
L3. Baseline 2ef975e. Three independent multi-minute art/data surfaces in parallel; parent owns shared bay.gd wiring, visual integration and Git. Existing .atl/ unrelated. No publication.
L4. Second image-only follow-up: image.png (9266ff6f). Sunset peach light, violet cloud shadows, depth and a smaller aircraft in rear three-quarter view. Use both images for S1.
L5. look at this terrain detai https://github.com/felixpy/tailfin
L6. Looked at Tailfin skyline and still, prefer dense urban forms and sharp aerial textures. Retain the local, offline approach. Route 4 test RED on base: missing above-cloud start and retry.
L7. Additional image-only follow-ups: ff528205 and 7c966eb2 (broadside over cloud breaks), 2e938d50 (clear terrain through scattered cloud). S1: inspect an unobstructed profile shot over the existing region.
L8. Additional image-only follow-up: 52ec3cbd (terrain relief and forest transitions in daylight). Side camera test RED on base. Targeting clearer texture through broken cloud cover.
L9. Side shot, camera restore, fourth route and retry GREEN in the isolated scene test. Baseline Vulkan render used for comparison. Godot GLB import should embed paint textures rather than extracting sidecar files.
L10. Saw stippled paint on the aircraft. Uncompressed embedded GLB import produced 0 mipmaps; Basis embedded mode produced 11 in the inspection scene. Keep embedded Basis mode for filtering at distance.
L11. T1 RED on former grid and spire, then GREEN including parent re-run of tests/buildings.gd and the integrated city. 2cf8b7a ~567 authored changed lines; kept conversion, rendering and matching collision together for consistent coordinates.
L12. T2 missing insets RED then GREEN: terrain test returned 28,434 trees and new mipmapped images. c49328a ~272 authored lines (~839 running). T1/T2 medium under_budget. Parent repeated both focused checks and rendered combined scene.
L13. T4 side camera and return, four starts, cloud shadows, TAA and facade filtering checked with Vulkan. Full run passed on AMD Radeon 860M. New screenshots are from Godot, not reference images.
L14. T3 Risk: item 3 (the Blender mesh helper is shared by the jet and bridge). Reimported MCP jet in Blender; inspected color and roughness maps. Differential default Blender build on 2ef975e and candidate both exited 0; bridge GLB byte-identical; only jet output, timing and existing deprecation warning locations/count changed. Optional MeshOptimizer absent on both; GLBs exported.
L15. 58596ec ~253 authored lines (~1092 running); medium under_budget. Parent repeated Blender import and both delegated headless checks.
L16. T1 reopened: verifier reproduced shrinking Transamerica outline on repeated contacts. Writer test RED [true,false], copied before interpolation, GREEN [true,true]. Recheck pending.
L17. Independent recheck: six consecutive identical flank hits; S2 fixed. 091d915 medium under_budget, open slice medium under_budget. S1/S3/S4 verified independently, default and jet-only generated identical aircraft. Clean-export probes and final scene checks passed.
L18. T3 ef301b1 ~490 lines (~1588 running). Independent verification passed. T3 high via item 3; native review consent pending. All implementation local; no publication. Applied no changes to the existing .atl/ registry.
L19. User: "1" (granted). Aircraft review approved; acknowledgement consumed the review authority. Two non-blocking suggestions for later: share paint projection constants and automate the jet-only rebuild checks already run manually. No corrections required. Local only.
