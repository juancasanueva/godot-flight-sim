# Realistic flight model

Objective: a second, force-based flight model per jet, chosen in Settings; the arcade model stays as it is.
Branch `feat/flight-model`, delivery `ask-on-risk` (merge only when the user asks). Runner: `python3 tests/run.py --memory N <names>`, `XDG_DATA_HOME` in scratch.

## Specs

Source: the proposal the user accepted (L1). Quoted words are from it.

- S1 "a setting, so you can still fly the way you do now": Settings has a row to pick Arcade or Realistic. Arcade is the default and stays exactly as today (assumption: old saves keep Arcade).
- S2 "give each one its own climb, turn, stall and ceiling": all 18 jets have their own thrust, drag, lift limit, g limit, roll rate, top speed and ceiling, close to public figures. "An A-10 would feel heavy and an F-22 would feel like a rocket."
- S3 "Every jet currently levels itself, never stalls and stops climbing at 5,800 m": in Realistic the wings stall, speed is paid for turns and climbs, and each jet climbs to its own ceiling. The self-levelling control modes and the mouse modes still work, as an autopilot over the same physics.
- S4 "blackout in hard turns": sustained g narrows and darkens the view, and it comes back when the pull ends.
- S5 "enemy pilots, missions and carrier landings are all tuned to today's handling, so I'd have to retune and test them too": in Realistic, enemies and campaign jets obey the limits of their own type; missions can be won; runway and carrier take-off, landing and the landing assist work with every jet.
- S6 Consequences of S2-S3: gauges read the real g, angle of attack, Mach and indicated airspeed; stall and g cues on the HUD; the sky and the ground look right up to the highest ceiling; a warning before the edge of the area, which is about 85 s across at Mach 2.
- Out of scope (not asked): fuel starvation, weight of the chosen weapons, spins, manual gear and flaps.

## Tasks

- [x] T1 (S2, S3) Performance table and force model behind `motion.gd`. Inline. 58d5038; `tests/flight_model.gd` over all 18 jets.
- [x] T2 (S1, S5) Setting, spawn in trim, runway, carrier, landing assist. Inline. 58d5038, 5ce5743; Arcade against main: 240,000 ticks, 0 different.
- [x] T3 (S4, S6) Pilot g effects, stall and g cues, buffet, vapour, airbrake. Inline. daf0a7d; `tests/realistic.gd`.
- [x] T4 (S6) Cockpit gauges. Inline. daf0a7d; the cockpit tests of all jets.
- [x] T5 (S5) Enemies and campaign jets, missions. Inline. `tests/bandit_flight.gd`, `tests/mission_course.gd` (18 jets), `tests/campaign_forces.gd`.
- [x] T6 (S6) Sky, haze and area edge from high up. Inline. `tests/realistic.gd` (heights).
- [x] T7 (S1-S6) Docs, differential check of Arcade, whole suite, independent verifier (high-risk item 3: `motion.gd` is shared). Inline, verifier delegated. b1da346, 95e23de, bb7b0a2, 9d062d1, 39b4ef3, 5517c43; 300 of 300 tests.

## Log

- L1 (2026-12-28) User, answering the proposal "Realistic flight model. Every jet currently levels itself, never stalls and stops climbing at 5,800 m. We could give each one its own climb, turn, stall and ceiling, plus blackout in hard turns. An A-10 would feel heavy and an F-22 would feel like a rocket. [...] I'd make the realistic flight model a setting, so you can still fly the way you do now. It's also the biggest risk on the list: enemy pilots, missions and carrier landings are all tuned to today's handling, so I'd have to retune and test them too. Shall I start with the flight model?": "yes, start with the flight model"
- L2 Map of dependents: gauges take g, AoA and Mach from one place (`viper_systems.gd` `_air`); speed on displays comes from `panel.speed_kt` and `picture.speed`; bandits copy the player's turn limit; landing assists write pitch and yaw with throttle 0; cirrus mirrors above 8 km; the settings page has room for a 15th row only with a tighter pitch.
- L3 Design: `motion.gd` keeps its interface and hands a tick to `flight/aero.gd` when one is attached. Rates come from an angle-of-attack command with limits, so the inner loop is stable at any tick rate; lift, drag and thrust are forces. Drag is solved from the published top speeds, so those hold by construction.
- L4 (2026-12-28) T5: a robot pilot that never evades fought 5 seeds per level in the F-16. Lost in Arcade 2, 3 and 5 of 5 (rookies, veterans, aces), in Realistic 2, 3 and 5 of 5; guns only 5 of 5 in both. No retuning. The robot wins Breakaway in 11 s and Iron Valley in 14 to 15 s in both models.
- L5 (2026-12-28) T6: from 14 km up everything past 45 degrees below the horizon was flat haze, cirrus was mirrored above 8 km and the southern ground of San Francisco stopped drawing 21 km from the eye, also straight below. Haze and clouds now reach farther above 5.8 km; clouds hide the end of the survey. Low down 18 pictures differ from main by no more than two runs of the same code. GPU time at 1600 x 900: 15 to 18 ms below 5.8 km, 11 to 17 ms from 9 to 19 km.
- L6 T4: pictures of 17 cockpits at 22 to 56 degrees angle of attack and at top speed: every scale and marker stays inside its instrument.
- L7 (2026-12-28) T7: the whole suite passed 298 of 300; the two others set the speed of a test picture without its indicated speed. An independent verifier found 2 blockers and 9 smaller faults: a jet that let go of the stick at lift-off touched the runway, which counted as a landing and cut the engine; the landing assist came down steeper than the wheels allow; auto-level stayed in a stall at low power; the horn went on under menus; Mach froze on the carrier; airbrake and gear leaked into the next flight; Mouse Aim climbed; the sky changed for the Arcade photo drone above 5.8 km, now 6.5 km; the drone jumped down to 6,500 m; the Su-35 showed another indicated speed than its head-up display; H left the words on. All 11 fixed with tests that failed before. Arcade against main again: 240,000 ticks, 0 different.
- L8 (2026-12-28) Recheck by the verifier: the first blocker holds (504 take-offs, 0 engine cuts). The second held everywhere but at San Carlos, whose 797 m 17 of 18 jets overran; the first round had missed it. The brakes now work as hard as the runway that is left asks for, up to 14 m/s2, and no jet overruns any airfield of the five cities. Also corrected: a hop that ends with the engine at idle counts as a landing, a downdraft no longer keeps the assist from touching down, and auto-level holds the nose up with the wheels down. Known: at a lever of .5 to .7 the Flagon, Kurnass and Warthog may settle back once after an early release in auto-level; the lever stays and a second pull takes off.
- L9 (2026-12-28) Whole suite on 916ede2: 300 of 300 in 19 min 47 s. Native review assessment: medium, not due. Left for the user: try it, push and merge.
