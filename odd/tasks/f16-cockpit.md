# F-16C Blender cockpit
Branch: feat/f16-cockpit · Delivery: ask-on-risk, ~1,600 authored lines forecast, local work units only.
Checks: Blender 5.3 offline export, Godot 4.8 cockpit scripts and rendered pilot views.
## Specs
S1 "lets do a new cockpit for the F16... use blender to create the cockpit that is exactly the same as these images:" — 24 supplied views, from 3ef0og6e.jpg to yxpr6wt6.jpg. Match the panel, consoles, controls, seat and pilot framing; check exports and compare in-game views. Assume Falcon, not the separate Barak.
S2 "I have this file in Downloads folder f-16c_cockpit_photogrammetry.glb  maybe it helps" — inspect as an optional reference.
S3 "It should look like this. The side panels do not look right" — match the new 21:44:40 photo at the console edges, instrument stacks and open footwells.
S4 "this should give you the frame layout so that your model fits" — use the isolated scan to fit the frame and console positions.
## Tasks
- T1 S1 Front panel and HUD frame · delegated parallel Blender art · verified · 0777ab1 · medium (under_budget)
- T2 S1 S3 S4 Consoles, rails and hands-on controls · delegated parallel Blender art, inline photo and scan refit verified · 6129af6, ecd3be6 · medium (under_budget)
- T3 S1 Seat, rear bulkhead and pedals · delegated parallel Blender art · verified · 251c7d6 · medium (under_budget)
- T4 S1 S2 S3 S4 Pilot view, instruments and Godot checks · inline after art · verified · ad41a2f · review granted, approved and acknowledged
## Log
L1 lets do a new cockpit for the F16... use blender to create the cockpit that is exactly the same as these images:
L2 2026-12-18 I have this file in Downloads folder f-16c_cockpit_photogrammetry.glb  maybe it helps
L3 Baseline a4e5cea. Blender imported the 105 MB scan with 21 meshes and two 8K textures. Use the clear front and side references rather than ship a heavy static scan. Use cockpit_01 for flying and shaded close-ups for details. No deterministic RED for new artwork; verify shapes, material boundaries and rendering. T1–3 are independent coordinate-aligned exports. Risk: none for standalone art.
L4 Blender reimport: 60,724 front + 69,882 side + 31,532 seat triangles. Godot import passed. 1,365 authored lines across three independently reversible art units. High risk item 3 for T4: cockpit selection and camera also serve other jets.
L5 2026-12-18 It should look like this. The side panels do not look right
L6 First pilot-eye render shows flat pale slabs directly under both MFDs and the sills ending above the instrument panel. Refit the flanks inline as one integrated correction; retain the open view of both live displays.
L7 2026-12-18 "open this model f-16c_cockpit_photogrammetry.glb in blander so I can see it" / "In blender with is open, hide everything except the cockpit interior" / "this should give you the frame layout so that your model fits"
L8 Measured scan sections: nearly level sills (5.8–6.0 scan units high), outboard stick and two open knee wells. Use MFD spacing as a relative scale, not a claim of survey accuracy.
L9 Blender comparison and Godot renders confirm narrower forward trays, visible engine dials and open knee wells. Focused test: RED on baseline ("Falcon needs its Blender cockpit with live HUD"), GREEN on Vulkan, including gunsight alignment and switching to the Barak and back.
L10 Ten headless regression scripts and Vulkan cockpit optics passed. Intermittent audio cleanup warning in showflight also seen on baseline. Independent verification found reversed bank on both displays; +30° regression failed then passed after matching the bank sign to the projected horizon. Independent Vulkan recheck passed. Photo and scan establish relative proportions, not exact dimensions or material matches. T4 keeps the instruments, integration and test together (~428 lines changed). Risk: item 3 (shared camera, cockpit selection, sight alignment).
L11 Review granted for the local changes through ad41a2f. Readability and reliability approved with three non-blocking follow-ups: calibrate HUD ladder displacement against nonzero pitch, keep reflection geometry in sync with the displays, and rename the Barak-only dashboard helper. Acknowledged review-cabdba83700980e5. No publication requested.
