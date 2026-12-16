# Bay Flight — playable San Francisco flight in Godot
Branch: feat/bay-flight • ask-on-risk, ~1400 authored lines forecast • local only.
Checks: Godot 4.8 headless tests, Blender asset inspection, rendered flight smoke test.
## Specs
S1. "I want to implement a flight simulator of an F16, with very high graphics details and realism. The flight model could be arcade like, but the visuals must be stunning." Check playable flight, camera and exterior.
S2. "Use blender mcp for the 3d models" Check exported geometry in Blender and Godot.
S3. "and use real world data from open sources, like openStreepMap or thatever. I want to fly in San Fransico for now. We can add more locations later." Verify data provenance, georeferencing, terrain and landmarks.
S4. "It must have a realistic atmospheric model, lighting, clouds, effects, etc" Inspect rendered scattering, lighting, cloud and water effects.
S5. "use godot engine" Launch and test with Godot.
## Tasks
- T1 S1/S2 — delegated, verified: original unarmed jet and Golden Gate assets via Blender MCP, independent model surface. 1658762.
- T2 S3 — delegated, verified: geodata and city, independent scenery surface. 56d8fb9.
- T3 S4/S5 — inline, verified: environment, lighting and ocean; d1030d6 and 3d388f4.
- T4 S1/S5 — inline, verified: flight controls, presentation, integration and checks. bd6f2c9.
## Log
L1. I want to implement a flight simulator of an F16, with very high graphics details and realism. The flight model could be arcade like, but the visuals must be stunning. Use blender mcp for the 3d models, and use real world data from open sources, like openStreepMap or thatever. I want to fly in San Fransico for now. We can add more locations later. It must have a realistic atmospheric model, lighting, clouds, effects, etc
L2. use godot engine
L3. I have initialized git locally
L4. I will add a remote now
L5. Confirmed unborn master. Two independent multi-minute art and geography builds in parallel, parent owns integration and Git. No remote Git operations. No pre-existing test runner or base behavior.
L6. I have added a remote
L7. Verified origin exists by name only. No fetch/push.
L8. Vulkan sky inspection: godot --audio-driver Dummy -s tests/sky.gd rendered sunward and east views. Added cloud jitter and adjusted tone mapping. Art-only, no deterministic RED. d1030d6 +248; initial assessment needs untracked inventory; reassess same slice after integration. Engram mirror recovered.
L9. T1 Blender MCP stdio generation and independent Blender reimport: 12404 jet and 62848 bridge triangles, valid meshes. Godot rendered both. 1658762 +336 authored (running ~580); assessment to repeat on clean inventory.
L10. T2 Godot isolated check rerun: 0 m at Golden Gate, 61 m at Presidio, 206 m in Marin. Updated waterfront inspected on Vulkan. ~321 authored lines, running ~901. Native committed assessments: sky + models open slice and models alone medium under_budget, scenery alone medium under_budget, no review due.
L11. 3d388f4 (+136 authored, medium under_budget) corrected cloud banding and added the above-cloud pass. Inspected sunrise, approach routes and 3600 m cloud tops.
L12. T4 motion RED missing model, obstacle RED deck and skyscraper, camera RED visibility deferred to next process; GREEN after integration. Stopped the audio loop outside flight to fix exit leaks. Headless checks, 1600x900 Vulkan captures and fresh checkout-index import/launch passed. No earlier CLI behavior for differential tests.
L13. bd6f2c9 (+559 authored, medium under_budget). Kept scene, controls, instrument panel and checks together as one playable unit. Total ~1600 authored lines. Risk: none. Root planning commit had no prior base. No native review due on assessed units. No push or PR. See README for play instructions and limitations.
