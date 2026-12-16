# San Francisco visual fidelity — improve the playable Godot world
Branch feat/bay-flight, ask-on-risk, ~1500 authored lines forecast. Godot 4.8 headless checks plus Vulkan frames and Blender asset checks.
## Specs
S1. "look at this https://github.com/diegocp01/experiments_and_benchmarks/tree/main/jet-gpt-6.3-astra-ultra  I waant something with this cuality." Compare the aircraft, light and scenery in gameplay. Reference also includes the attached image.png with elevated, oblique aircraft framing over soft layered clouds.
S2. "real buildings with very nice 3d models" Verify georeferenced footprints and detailed skyline in the existing city.
S3. "better terrain textures" and "look at this terrain detai https://github.com/felixpy/tailfin" Verify improvement in the San Francisco flight area.
S4. "better F16 model, etc" Inspect original, unarmed Blender MCP exterior in flight.
## Tasks
- T1 S2 — delegated active, real buildings, skyline and collision; commit pending.
- T2 S3 — delegated active, sharper terrain and surface detail; commit pending.
- T3 S4 — delegated active, modeled and textured aircraft; commit pending.
- T4 S1 — inline active, light, cloud and framing pass, integration and visual verification; commit pending.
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
