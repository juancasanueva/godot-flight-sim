# Bandits: intelligent enemy aircraft

Objective: enemy fighters that hunt the player, shoot back and can be fought, dodged and survived. Branch `feat/bandits`, base `f042953`, delivery ask-on-risk (nothing is pushed without a request).
Tests: `godot --headless --path . -s tests/<name>.gd`. Heavy jobs run one at a time under a 7 GB memory cap.

## Specs

- S1. "Enemy fighters that actively hunt you and fire back."
- S2. "Dogfights with evasive maneuvers."
- S3. "Incoming missile warnings and warning tones."
- S4. "Flares and chaff."
- S5. "Different enemy pilot skill levels."
- S6. "Aircraft damage, engine fires and ejection."
- S7. (assumption) The fight is a new mission, "Dogfight", on the F3 board, in all five cities. Four bandits arrive in two pairs. Beating Rookies earns bronze, Veterans silver and Aces gold.
- S8. (assumption) The five existing missions, the range and free flight keep their behaviour. TOTAL WAR's Su-35s stay passive.
- S9. (assumption) Every letter key is taken, so in the dogfight only, X releases flares and Shift+X chaff in place of the spotting camera. Holding Backspace for a second ejects, in any flight.
- S10. (assumption) Replay shows the fight as it happened: poses, shots, decoys, smoke and fire are functions of the sortie clock.
- S11. (assumption) No local model is required: a checkout without `models/local` gets simple shapes.
- S12. "I want a better HUD when we have weapons on, something like Ace Combat 8". (assumption) It applies whenever a weapon is selected, in every city and mission; with weapons safe the present HUD stays. Reference: the publisher's strategy guide. One green stroke HUD that turns red when an enemy locks on; SPEED and ALT boxes beside the centre; square radar with a turning compass at the lower left; weapon list, flares, damage and aircraft silhouette at the lower right; time, tally and target at the upper left; square containers for aircraft and hexagons for surface targets, red once locked; boxed MISSILE ALERT and SHOOT.
- S13. (assumption) In the dogfight the player carries four of each air-to-air missile, because unlimited missiles from 9 km end the fight before it starts. Other missions keep unlimited missiles.
- S14. "we should also have a radar to know were the enemies are". (assumption) The radar shows whenever a weapon is selected, and always in a mission with enemies, even with weapons safe.

## Tasks

- [x] T1. (S1, S2, S5, S7, S8, S10, S11) Bandit flight, tactics, skill levels, the mission and its board. Inline.
- [x] T2. (S1, S6, S10) Enemy cannon and guided missiles; damage, engine fire and loss of the player's jet. Inline.
- [x] T3. (S3, S4, S9, S10) Threat display, warning tones, flares and chaff for both sides. Inline.
- [x] T3b. (S3, S12, S14) Combat HUD with radar, weapon list, damage, containers and warnings. Inline.
- [x] T4. (S6, S9, S10) Ejection for both sides, with a Blender-built seat and parachute. Inline.
- [x] T5. (S1-S14) All cities, balance, frame cost, documentation and the full suite. Inline.

## Log

- L1. (2026-12-22) "lets implement a new feature: Intelligent enemy aircraft

    Enemy fighters that actively hunt you and fire back.
    Dogfights with evasive maneuvers.
    Incoming missile warnings and warning tones.
    Flares and chaff.
    Different enemy pilot skill levels.
    Aircraft damage, engine fires and ejection."
- L2. Findings: mission targets already run on the sortie clock with locks, shots, hits and replay (`flight/gunnery/range.gd`), but nothing shoots back and the player has no health. The player's missiles never miss, so a bandit needs a way to spoof them. The mission board opens in San Francisco only.

- L3. (T1) `flight/dogfight/{pilots,arena,bandit,duel}.gd`: bandits fly inside the player's own turn and speed limits, record their path and replay it. The board has a sixth row with the pilot choice; regional cities now open the board on F3 with only the Dogfight (it opened the flight map before, which stays on M). RED first: `dogfight` failed with "No dogfight on the board". GREEN: dogfight, bandit_flight, missions, mission_board, total_war, invasion, mission_combat, controls, offline_replay_cuts, nyc_flight, cape_flight, paris_transitions.
- L4. (T2) `hull.gd` (health, thrust and control loss, engine fire, seven seconds to the explosion), `threats.gd` (missiles with motor, turn limit and proportional navigation; extends the player's missile renderer), `wake.gd` (smoke and flames as a function of time), cannon per bandit through the existing `Rounds`, enemy hits in the player's journal marked `enemy`. Measured: an idle jet is lost in 37 s against Rookies, 24 s against Veterans, 23 s against Aces; the mission adds at most 0.5 ms to a physics tick.
- L5. (2026-12-22) "I want a better HUD when we have weapons on, something like Ace Combat 8"
- L6. (2026-12-22) "we should also have a radar to know were the enemies are"
- L7. (T3) `decoys.gd`, `alarms.gd`, seekers that can be fooled in `threats.gd`, bandits that release their own salvos, missile stock in `cannon.gd` (empty means unlimited). Two well-timed salvos leave a missile hitting about one time in six; bare it always hits a jet flying straight.
- L8. (T3b) `stroke.gd` (vector lettering), `combat_hud.gd` (state gathered in `refresh()`, tested; drawing apart), restyled containers in `target_lock.gd`; the mission panel and the flight instruments give way while it shows. RED: no `combat` on the cannon. Found on the way: `Vector2` rounded the start of an engine fire past the present moment (`hull.gd` now keeps 64-bit times), and `tests/gun_rounds.gd` failed on a real display since before this branch because it hid its own targets. `missiles` and `gun_rounds` also pass on the GPU, where they read pixels.
- L9. (T4) `models/ejection.py` (seat, seated and hanging pilot, parachute), `flight/ejection/escape.gd` (one pilot's whole path computed when the handle is pulled, shared by player and bandits), `flight/ejection/ejection.gd` (handle, empty jet, cameras, sounds). It runs inside the CRASH state and keeps the sortie clock and the recording going, so the replay contains the escape. RED: "No way out of the jet". GREEN: ejection, dogfight, bandit_weapons, countermeasures, controls, impact, cinema, missions, mission_board, settings, combat_hud. F1 guide rows respaced; its Photo and Replay groups overlapped before this branch.
- L10. (T5) Checks in all five cities: same fights, about 1 ms per physics tick at most in normal play; the fight's own drawing costs 0.3 ms of GPU time at 1080p. Found and fixed: the first enemy launch froze the game for 390 ms while the missile models loaded (now loaded with the mission); bandits zoomed up to 8,300 m, over the player's 5,800 m ceiling (RED/GREEN in `bandit_flight`). Balance, tried with a simple autopilot: one missile led to a fatal engine fire, so missile damage went from 62-30 to 48-24, fire starts below 40% and burns 1.6 per second, the first launch waits nine seconds, chaff helps slightly more head-on. The autopilot now survives Rookies, loses about half of the fights against Veterans and most against Aces; it is a poor marksman and seldom shoots down all four. Not play-tested by a person.
- L11. (T5) Full suite: 246 headless tests pass without errors. `flyby` and `performance` pass on the GPU display; `performance` prints one "resource still in use at exit" line, not traced to this branch or to main.
- L12. (2026-12-22) "when I have an enemy locked, its square turns red and a red diamond appears when I can shoot... but as a shoot, the square turns green and the diamond disapears. I want the diamond to stay and the square and diamond in red". `target_lock.marked` now drives both, apart from the SHOOT cue: red while a missile can leave or is on its way. RED/GREEN in `missiles`, also read from pixels on the GPU.
