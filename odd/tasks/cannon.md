# Fleet cannon and offshore practice range — feat/cannon-range
Delivery: ask-on-risk, forecast ~1,900 authored lines. Offline Godot 4.8 headless tests + Vulkan captures. Local work units only.
## Specs
S1 "I want to implement gun firing from the aircraft. With very nice effects and it shout hit things. How can we do that?" / "Go ahead and implement all of them" — "Hold **Left Mouse Button** to fire." "Aircraft-specific gun positions, sounds and firing rates." "Rotating barrels on the A-10." "Muzzle flashes, smoke, heat distortion and subtle camera vibration." "Glowing tracers visible from the cockpit and external cameras."
S2 "Projectiles inherit aircraft velocity." "Gravity, aerodynamic drag and limited dispersion." "Continuous collision detection so fast projectiles don't pass through objects." "Ammunition counters and a HUD aiming reticle."
S3 "Ocean" — "Water columns, spray and expanding ripples"; "Ground" — "Dust clouds, dirt fragments and impact marks"; "Buildings" — "Concrete debris, dust and bullet holes"; "Metal" — "Sparks, ricochets and smoke"; "Training targets" — "Explosions, debris and persistent fires".
S4 "Moving and stationary practice targets." "Target drones." "Decommissioned vehicles and vessels." "A dedicated training range outside San Francisco Bay."
S5 "Different firing sounds inside and outside the cockpit." "Nighttime flashes illuminating the aircraft." "Gunfire and impacts recorded in replays." "Slow-motion projectile and impact cameras."
S6 "Use pooled projectiles, GPU particles and batched tracers to minimize the impact on FPS."
## Tasks
T1 S2/S3 delegated: swept scenery queries, independent of presentation. Done 3d1a2bd.
T2 S3/S4 delegated: range geometry, motion, damage and wrecks. Done a1bcdba.
T3 S3/S6 delegated: deterministic batched impact particles and decals. Done e8aa012.
T4 S1/S2/S5/S6 inline: projectile pool, gun profiles, tracers, sound, muzzle and recoil. Done c384677.
T5 S1–S6 inline: input, route, HUD, replay camera, guide and integrated checks. Done 61976cd. Independent verification for item 3 shared game controls and replay.
T6 S2 inline: isolated terrain crossing regression, RED missed graze on 662df4c, GREEN 1fbbd90.
T7 S2/S4 inline: moving target sweep and timing regression. Done a72f736.
## Log
L1 I want to implement gun firing from the aircraft. With very nice effects and it shout hit things. How can we do that?
L2 Go ahead and implement all of them
L3 Base 4d9efca. Parallel disjoint simulation queries, range and particle units; parent owns shared integration. Assumption: arcade tuning, destructive damage only on dedicated range targets. Validate headlessly and inspect rendered views.
L4 T1–T4: tests failed before implementation (missing scripts or missed contacts); fixed submerged flames and end-of-path clipping. All five focused tests passed including parent reruns, plus isolated range and impact Vulkan renders. Four units medium under_budget, 1365 authored lines. Risk: none in isolated components.
L5 T5: RED no map start or gun; GREEN range launch, input, HUD, cockpit, persistent wrecks, replay, pod removal, reset. Inspected nine Vulkan views including the night rotary burst, retuned the flare and impact framing. Chart and replay_resume stdout/stderr/exit matched baseline.
L6 110/110 headless scripts passed, excluding the two GPU benchmarks; showflight had the existing two-ObjectDB shutdown warning. Independent verification passed S1–S6 (risk item 3, shared controls and replay). Folded its viewport, prior routes and full A-10 belt rollover probes into gunnery.gd; reran successfully with and without local models. The integration unit exceeds the line guideline to keep end-to-end regression coverage alongside the feature.
L7 2026-12-18 "1" — review granted. R3-001: 662df4c corrected two ridge misses; all six gunnery tests passed but targeted validation found a shallower crossing still missed.
L8 2026-12-18 "yes" — authorized release of that rejection for a new fix and review. Release committed; original rejection unchanged.
L9 T6: the 9.99999 m crossing now registers and the 10.00001 m shot clears the 10 m summit. All six headless gun tests passed. Risk: none for the isolated sweep fix.
L10 2026-12-18 "1" — fresh review granted. R3-001: reproduced a moving tail miss and a premature nose hit when freezing a drone at the end of the tick. Sweeping relative to its timed poses fixed both; added near-miss and partial-tick checks. All six headless gunnery tests passed. Risk: none for the private gun sweep callback.
L11 Review approved through a72f736 after targeted validation; acknowledgement consumed. 1,926 net-diff authored additions/deletions excluding UIDs before closeout. Non-blocking follow-ups: hide the replay hint when footage expires and consolidate trajectory constants. Local only.
