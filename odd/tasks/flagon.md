# Sukhoi Su-15TM Flagon — optional local aircraft
Branch feat/su-15tm from 0cf59ed · ask-on-risk (~550 authored lines) · Blender offline, Godot headless and Vulkan.
## Specs
S1 “lets do another aircraft Su-15 TM its here: /home/juancasanueva/Downloads/sukhoi_su-15tm.glb.” Verify supplied model in hangar and flight alongside fleet.
S2 “And use for the payload the missiles that come with the model” Verify source missile pair selectable, retained into flight.
S3 “and the gun pods” Verify source gun pod pair independently selectable, including both and Clean.
## Tasks
T1 S1–S3 delegated, done 89f1723 (geometry RED → GREEN): converter, local model and geometry checks. Disjoint parallel model unit.
T2 S2–S3 delegated, done db30b92 (native masks RED → GREEN): native payload selection and persistence tests. Disjoint parallel loadout unit.
T3 S1–S3 delegated, done 9b41025 (registry RED → GREEN): aircraft registration, mechanics, hangar selector and integration tests. Disjoint parallel flight unit.
T4 S1–S3 inline, done: Vulkan render and integration checks in 9b41025; delegated suite and independent item 3 verification passed.
## Log
L1 lets do another aircraft Su-15 TM its here: /home/juancasanueva/Downloads/sukhoi_su-15tm.glb. And use for the payload the missiles that come with the model
L2 2026-12-17: and the gun pods
L3 Contract: Flagon, Su-15TM, models/local/flagon.glb with mesh roots FlagonBody, FlagonCanopy, FlagonFrame (moving), FlagonDeck (fixed), FlagonMissiles and FlagonGunPods, Pilot, Helmet, {Nose,Port,Starboard}{Gear,Wheel,Door}. Assume default full, bits 1 missiles, 2 pods, Clean 0. Godot transform from raw accessors (-3.825*x, 3.825*z-.294, 3.825*y), each wheel floor -2. T2/T3 risk item 3 shared fleet and aircraft behavior. Parent owns git and integration.
L4 T1 missing GLB → reproducible Blender conversion and geometry test passed. T2 missing loadout/persistence → all masks passed with Barak independence. T3 missing registry and airbrakes → registered and rendered in hangar and flight. Vulkan inspection of all four configurations exposed clipped labels; failing text-fit assertions now pass with wider Su-15TM slots.
L5 94/94 headless tests passed, including all three Su-15TM checks. Existing showflight shutdown warning (2 leaked ObjectDB instances). Vulkan recheck passed with both captions fully visible. GPU benchmarks out of scope. Independent item 3 check against 0cf59ed: S1–S3 met, other fleet order and Barak profile unchanged, all 508 missile and 1,228 pod triangles matched source at 1 mm. Added and passed the pods-only and repeated Clean switch/resume probe.
L6 89f1723: 311 lines including tracker and UID files; medium under_budget. T2 shared selection and defaults risk item 3.
L7 db30b92: 110 more lines including tracker and UID. First slice (417 changed lines assessed): high via item 3, consent granted, approved and acknowledged, authority burned. T3 risk item 3: shared selector, fleet registry and control shader.
L8 9b41025: 246 more lines including tracker and UID. High via item 3; consent granted, approved and acknowledged, authority burned. Advisory R3-001: canopy assertion checks parenting, not transform changes; open canopy visually inspected in Vulkan. Follow-up test improvement, not a blocking correction.
L9 Local feature complete. 656 authored changed lines through 9b41025 (net diff excluding generated UIDs). No publication requested. Source and converted GLB stay local.
