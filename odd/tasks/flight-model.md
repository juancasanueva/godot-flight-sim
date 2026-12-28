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

- [ ] T1 (S2, S3) Performance table and force model behind `motion.gd`. Inline.
- [ ] T2 (S1, S5) Setting, spawn in trim, runway, carrier, landing assist. Inline.
- [ ] T3 (S4, S6) Pilot g effects, stall and g cues, buffet, vapour, airbrake. Inline.
- [ ] T4 (S6) Cockpit gauges. Inline.
- [ ] T5 (S5) Enemies and campaign jets, missions. Inline.
- [ ] T6 (S6) Sky, haze and area edge from high up. Inline.
- [ ] T7 (S1-S6) Docs, differential check of Arcade, whole suite, independent verifier (high-risk item 3: `motion.gd` is shared).

## Log

- L1 (2026-12-28) User, answering the proposal "Realistic flight model. Every jet currently levels itself, never stalls and stops climbing at 5,800 m. We could give each one its own climb, turn, stall and ceiling, plus blackout in hard turns. An A-10 would feel heavy and an F-22 would feel like a rocket. [...] I'd make the realistic flight model a setting, so you can still fly the way you do now. It's also the biggest risk on the list: enemy pilots, missions and carrier landings are all tuned to today's handling, so I'd have to retune and test them too. Shall I start with the flight model?": "yes, start with the flight model"
- L2 Map of dependents: gauges take g, AoA and Mach from one place (`viper_systems.gd` `_air`); speed on displays comes from `panel.speed_kt` and `picture.speed`; bandits copy the player's turn limit; landing assists write pitch and yaw with throttle 0; cirrus mirrors above 8 km; the settings page has room for a 15th row only with a tighter pitch.
- L3 Design: `motion.gd` keeps its interface and hands a tick to `flight/aero.gd` when one is attached. Rates come from an angle-of-attack command with limits, so the inner loop is stable at any tick rate; lift, drag and thrust are forces. Drag is solved from the published top speeds, so those hold by construction.
