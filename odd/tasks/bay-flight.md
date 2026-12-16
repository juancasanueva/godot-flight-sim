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
- T1 S1/S2 — delegated, active: original unarmed jet and Golden Gate assets via Blender MCP, independent model surface. Commit pending.
- T2 S3 — delegated, active: geodata and city, independent scenery surface. Commit pending.
- T3 S4/S5 — inline, active: environment, lighting and ocean; integrates with scenery. Commit pending.
- T4 S1/S5 — inline, active: flight controls, presentation, integration and checks. Commit pending.
## Log
L1. I want to implement a flight simulator of an F16, with very high graphics details and realism. The flight model could be arcade like, but the visuals must be stunning. Use blender mcp for the 3d models, and use real world data from open sources, like openStreepMap or thatever. I want to fly in San Fransico for now. We can add more locations later. It must have a realistic atmospheric model, lighting, clouds, effects, etc
L2. use godot engine
L3. I have initialized git locally
L4. I will add a remote now
L5. Confirmed unborn master. Two independent multi-minute art and geography builds in parallel, parent owns integration and Git. No remote Git operations. No pre-existing test runner or base behavior.
L6. I have added a remote
L7. Verified origin exists by name only. No fetch/push.
