# TOTAL WAR · feat/total-war
Solo invasion mission, preflight map and route guidance. Godot 4.8 headless checks and Vulkan captures.
Delivery: ask-on-risk, ~980 authored lines forecast; local work units only. Base 80386ec.
## Specs
S1 "I want to add a new mission called TOTAL WAR which is to invasion of SanFrancisco by Rusian forces (air, ground and sea)." Check board, launch, combat and debrief.
S2 "Before the mission starts I want a planning view with the map, with the rusian forces using APP6 symbology, and the ability to add a route fot me to follow." Check map matches simulated contacts, route editing, cancellation, launch and guidance.
S3 "I am the only defender. The enemy is sending all that he has. Lots of tanks, planes ans ships." Check solo play and moving air, ground and naval groups.
## Tasks
T1 S1/S3 delegated, done (3f6aec8): invasion opponents and terrain/weapon checks. Independent simulation files; Risk: none.
T2 S2 delegated, done (9e658b3): route planner and hostile symbols with controls tests. Independent map files; Risk: none.
T3 S1–S3 inline, done (98e5259): mission board, state transitions, HUD guidance, solo play, integration tests and player guide. Risk: item 3 (shared mission and input paths).
T4 S1–S3 delegated, passed (98e5259): independent regression probes for shared mission and input paths, related suite. Parent checks renders.
## Log
L1 I want to add a new mission called TOTAL WAR which is to invasion of SanFrancisco by Rusian forces (air, ground and sea). Before the mission starts I want a planning view with the map, with the rusian forces using APP6 symbology, and the ability to add a route fot me to follow. I am the only defender. The enemy is sending all that he has. Lots of tanks, planes ans ships.
L2 2026-12-18 "while you work, run the game so i can play" — launched prior build under Godot 4.8. Leave player session untouched.
L3 Assumptions: 16 fighters, 24 tanks, 8 ships; 12-minute defense. Plot optional numbered waypoints. T1 and T2 run in parallel on disjoint surfaces, with parent owning integration and git.
L4 T1 invasion.gd missing → headless invasion OK, parent repeated. 330 lines incl log; medium under_budget.
L5 T2 planner missing → headless mission_planner OK, parent repeated. 299 changed lines; 629 cumulative. Medium under_budget.
L6 T3 missing mission → headless TOTAL WAR OK. Missing in-flight breakdown → green. Isolated Vulkan launch, planner, solo guidance and simulated victory all passed, reviewing shared seams before commit.
L7 Independent probes against 80386ec and candidate passed all specs, including missile kills and 450 m capture boundary. Added probes to total_war; headless rerun OK. Headless regression suite passed: mission_board, mission_combat, mission_course, missions, chart, formation, wingmen, gun_range, missiles, gunnery. Game session ended (143).
L8 Final Vulkan run passed with gameplay, map and debrief captures. T3 304 changed lines, 933 cumulative. High risk, item 3; native review pending on the committed slice.
L9 2026-12-18 "1" — review granted. Readability and reliability approved through 98e5259; acknowledgement consumed. No blockers. Follow-ups: derive roster total, name reserved map areas, strengthen clock-pause and final-marker assertions. Log-only closure; 939 cumulative lines.
