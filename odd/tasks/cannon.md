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
T1 S2/S3 delegated: swept scenery queries, independent of presentation. Active.
T2 S3/S4 delegated: range geometry, motion, damage and wrecks. Active.
T3 S3/S6 delegated: deterministic batched impact particles and decals. Active.
T4 S1/S2/S5/S6 inline: projectile pool, gun profiles, tracers, sound, muzzle and recoil. Pending.
T5 S1–S6 inline: input, route, HUD, replay camera, guide and integrated checks. Pending. Independent verification for item 3 shared game controls and replay.
## Log
L1 I want to implement gun firing from the aircraft. With very nice effects and it shout hit things. How can we do that?
L2 Go ahead and implement all of them
L3 Base 4d9efca. Parallel disjoint simulation queries, range and particle units; parent owns shared integration. Assumption: arcade tuning, destructive damage only on dedicated range targets. Validate headlessly and inspect rendered views.
