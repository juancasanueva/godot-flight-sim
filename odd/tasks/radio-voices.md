# Radio voices

Objective: people speak in the game: wingmen, AWACS, the tower, the carrier, the back seat and the cockpit warnings, with subtitles.
Branch `feat/radio-voices`, delivery `ask-on-risk` (merge only when the user asks). Runner: `python3 tests/run.py --memory N <names>`, `XDG_DATA_HOME` in scratch.

## Specs

Source: the proposals the user accepted (L1). Quoted words are from them. (A) marks an assumption.

- S1 "cockpit warnings ("Pull up!")": a clean voice in the cockpit says "Pull up!" before the jet hits the ground, warns of low altitude in a descent, engine fire and the last decoys. It keeps quiet on a landing approach.
- S2 "radio calls from your wingmen": in TOTAL WAR the wingmen speak: check-in, "Fox two!", splash, being attacked, hit or down, the answer to every order, "Break left!" when a missile comes at the player. Other friendly flights nearby are heard too (A).
- S3 "a radar controller calling out enemies" / "AWACS": bearing, range and number of the enemy in Dogfight and, while an AWACS is on station, in TOTAL WAR; the second pair, a missile launch, the last kill, the edge of the area.
- S4 "tower clearances": cleared for take-off and to land with runway and wind at every airfield of the five cities; the landing signal officer on the carrier.
- S5 "hearing "Fox two!" or "Break left!"" in the dogfights and the campaign. The player has no wingmen in a dogfight, so the player's own voice calls the shots (A); the warning comes from the back seat in two-seat jets, else from a wingman, else from AWACS (A). The side to break to is right.
- S6 "the airport radio is just mumbling near SFO": real speech with fictional airlines replaces it, at the main airports of all five cities (A).
- S7 (A) Every call has a subtitle, except what the airliners say to their tower. The setting "Airport radio" becomes "Radio": off, on with subtitles, on without; saved 0 and 1 keep their meaning; N still switches it. Voices stop under menus, pause, photo and replay.
- S8 (A) The voices are made offline with an openly licensed model and shipped as files: no network, no speech engine in the game. Source texts, generator, licence and credits are in the repository.
- Out of scope (not asked): speech recognition, a radio menu, voices of the enemy, other languages.

## Tasks

- [x] T1 (S8) Script, generator, check by transcription, voice banks. Inline. bd49a3c.
- [x] T2 (S7) Radio channel: queue, priorities, subtitles, setting, silence under menus. Inline. ba2ad94.
- [x] T3 (S1, S3, S5) Fights: shots, kills, warnings, AWACS, cockpit voice. Inline. b80ea53, ba2ad94, 73a1dc9.
- [x] T4 (S2, S3) Campaign: wingmen, other flights, AWACS on station. Inline. b80ea53, ba2ad94, 73a1dc9.
- [x] T5 (S4, S6) Tower, carrier, airport chatter. Inline. ba2ad94, 73a1dc9.
- [x] T6 (S1-S8) Docs, whole suite, assessment. Inline. 0b703d3, cf56d94, 827b8d3.

## Log

- L1 (2026-12-28) User, answering "I'd do voices next. The dogfights and the campaign already have the events to talk about, so hearing "Fox two!" or "Break left!" would add a lot of life for a moderate amount of work. Shall I start with voices?": "yes, start with voices". The proposal in the list: "Voices: radio calls from your wingmen, the tower and AWACS"; in an earlier list: "Voices. Nobody speaks in the game: wingmen answer in text, and the airport radio is just mumbling near SFO. We could add cockpit warnings ("Pull up!"), wingmen, a radar controller calling out enemies, and tower clearances."
- L2 Kokoro-82M (Apache-2.0) through kokoro-onnx (MIT) speaks four times faster than real time without a GPU. Twelve voices stayed understandable for a speech recogniser through a telephone band filter.
- L3 The game has no signals for its events. The radio reads them from the clock of the sortie: whatever happened since the last look. No list has to be kept in step.
- L4 Design: `flight/radio/`: `script.py` (texts and cast), `studio.py` (speech, filter, check), `pack.gd` (one compressed bank per speaker with its subtitles), `radio.gd` (queue and player) and one listener per place where something happens.
- L5 T1: 1,103 clips, 7 MB. A speech recogniser hears isolated clips with a similarity of .93 to the text; whole calls are understood word for word, also over the engine at full power.
- L6 T2: over the engine the voices are 13 dB louder in the cockpit and 8 dB outside. The radio costs 0.01 ms a frame; a bank loads in 1 ms.
- L7 T3-T5: a robot flew a dogfight in the F-16 and the F-15E and a strike in TOTAL WAR; the calls were read through in order. Changed after it: a missile right behind another is a short "Another one!", and nobody talks about the fire of a lost jet.
- L8 Independent check of the shared code (item 3) and of S1-S8: no regression. Found and fixed with tests in 73a1dc9: the tower named the wrong one of two parallel runways, no "Pull up!" on a shallow way into the water, the controller saw a parachute without being there; also the score after switching the radio off, the own kill lost behind a long report, a tower in the middle of a dogfight, no second clearance after a low go-around, bombs announced by a wingman out of range, flares asked for when there are none.
- L9 Recheck: everything closed but the two runways of Santos Dumont, 2 to 49 m apart on the approach; that and a deck crew gone silent in a dogfight are fixed in cf56d94. Accepted: whoever circles low through an approach is cleared again on every lap.
- L10 Whole suite: 301 of 302. `campaign_forces` had left no enemy for the player, because the wingmen were faster; the test now stops at the last one (827b8d3). It passed three times after that. The seven tests that the last fixes touch passed again. Assessment of the branch: medium, no review due.
- Risk: item 3 (missiles, threats, sortie, deck, settings and soundscape are shared); one independent check, no regression.
