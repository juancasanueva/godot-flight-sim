# Eurofighter Typhoon · feat/typhoon
Integrate the supplied jet with the existing hangar and flight systems. Godot 4.8 headless checks and rendered inspection.
Base e7a6f9c. Delivery: ask-on-risk, ~950 authored lines estimated, local work units only.
## Specs
S1 "lets add another aircraft. eurofighter_typhoon_-_fighter_jet_-_free.glb." — bundle the supplied model, verify aircraft selection, landing gear, crew, canards, twin engines and flight.
S2 "For the weapons, use the weapons we already have, and make each pylon can get whatever weapon that the real eurofighter can use..." — individual hangar choices from existing compatible art, including empty. Verify physical placement, allowed options, persistence and switching aircraft. Assumption: visual loadouts as on Gripen, not a change to combat modes.
## Tasks
T1 S1 delegated, active: model rig, attribution and asset tests. Independent asset work parallel with T2. Risk: none.
T2 S2 delegated, active: per-station kit, editor, persistence, docs and fixture tests. Independent loadout unit in parallel with T1. Risk: item 3 shared loadouts.
T3 S1–S2 inline, pending: register, fit equipment to measured geometry, animate and verify in hangar/flight; guide and integration tests. Risk: item 3 shared fleet.
T4 S1–S2 delegated, pending: independent verification of shared behavior and regression suites.
## Log
L1 lets add another aircraft. eurofighter_typhoon_-_fighter_jet_-_free.glb. For the weapons, use the weapons we already have, and make each pylon can get whatever weapon that the real eurofighter can use...
L2 Model by bohmerang, CC BY-NC-SA 4.0. Use Typhoon prefix. Game numbering from left wing to right: 1/13 stub AIM-9; 2/12 outboard AIM-9, AIM-120, GBU-12, small JDAM; 3/11 mid GBU-12, GBU-24, small JDAM; 4/10 inner same plus AIM-120; 5/6/8/9 fuselage AIM-120; 7 center Sniper or GBU-12. One per station. Composite game layout, not a certification table: use small JDAM as a GBU-54 family stand-in, heavy LGB restricted to heavy wing stations. No Gripen-only HARM override. References: https://www.eurofighter.com/the-aircraft/on-mission ; https://www.helitavia.com/books/Mil%20Av%20Sys/Wiley%20-%20Military%20Avionics%20Systems.pdf#page=376 tables 9.2–3 ; https://www.armyrecognition.com/military-products/air/fighter/eurofighter-typhoon-multirole-fighter-aircraft-technical-data-sheet ; https://news.lockheedmartin.com/2016-09-28-Lockheed-Martins-Sniper-Advanced-Targeting-Pod-Continues-Platform-Expansion-with-Eurofighter-Typhoon
