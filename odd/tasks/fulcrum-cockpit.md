# MiG-29 pilot cockpit

Objective: a modelled MiG-29 (9-12) pilot station, at the level of the Su-35 and F-14A ones. Branch `feat/fulcrum-cockpit` from `main` (87d26ff).
Delivery: `ask-on-risk`; push and merge only when the user asks.
Tests: `python3 -u tests/run.py --memory 7 <names>`; whole suite under a 7 GB memory limit.

## Specs

- **S1** User: "now lets do the Mig-29 cockpit. [picture] Have a look at the DCS manual to get all the info."
- **S2** User: "In my image, please note that the mirrors are folded and I want them unfolded like we did in the Su-35". Three live mirrors: one over the crown, one on each side of the bow. The crown mirror shows in the default view (accepted earlier for the Su-35). "the mirrors whould be these shapes" [picture of an X-Plane MiG-29]: arc segments that follow the bow.
- **S3** Front panel as in the picture and manual figures 1-4: weapon panel PSR-31, αny gauge, airspeed, altimeter, KPP attitude director, PNP course indicator, DA-200 climb and turn, M/V gauge, clock, radar altimeter, RPM, two exhaust temperatures, fuel tape and range, oxygen and pressure tapes, ramp gauge, gear and flap silhouette, EKRAN message screen, SPO-15 threat lights, annunciator column, pedestal. Every dial moves with the flight; Cyrillic labels, metric units.
- **S4** Narrow head-up display between two posts with its padded box and control panel (ЯРК, ТЕСТ, СЕТКА), and the ИПВ screen that repeats the head-up picture. Assumption: that screen can also be switched to a tactical picture and other pages with the display keys of the game, as in the other jets.
- **S5** Canopy bow of the picture: round arch with worn paint, pinkish sealant along its outer edge, compass at its upper right, brackets to the head-up display, wide feet; no gaps through the panel, hood or walls.
- **S6** Left and right consoles of manual figures 39 and 58, control stick and twin throttle grips.
- **S7** Clickable start-up controls, placards, night lighting and damage behave as in the other modelled jets. Other aircraft keep their behaviour.
- **S8** User: "should the mig29 cockpir interior be soviet blue like the Su-35?" [picture of the DCS MiG-29]: the interior is the emerald turquoise of that picture, greener than the Su-35.

## Tasks

- [x] T1 (S3, S4, S5, S8) `fulcrum_front.py`: panel, HUD, annunciators. Route: inline.
- [x] T2 (S2, S5, S6, S8) `fulcrum_sides.py`, `fulcrum_canopy.py`, seat variant. Route: inline.
- [x] T3 (S3, S4, S7) Godot station, systems, live faces, ИПВ pages, registration, tests. Route: inline.
- [x] T4 (S1-S8) Checks by eye (noon, night, fight, landing, start-up), frame time, documents, whole suite. Route: inline.

## Log

- **L1** (2026-12-23) User request, verbatim: "now lets do the Mig-29 cockpit. [Image: 1994688052_29scockpit.jpg] Have a look at the DCS manual to get all the info. In my image, please note that the mirrors are folded and I want them unfolded like we did in the Su-35"
- Sources, for reference only (all geometry and drawing is original): the user's picture and Eagle Dynamics' public "DCS MiG-29A Early Access Manual EN", pages 7-69.
- Inline route: the parts share one coordinate system and are not independent.
- **L2** (2026-12-23) "the mirrors whould be these shapes" [picture of an X-Plane MiG-29 cockpit]. S2 updated; the three mirrors are arc segments along the bow.
- **L3** (2026-12-23) "should the mig29 cockpir interior be soviet blue like the Su-35?", then a picture of the DCS MiG-29 in emerald turquoise. S8 added; shell, panel, walls and bow repainted.
- Shared code: `canopy_kit.py` took over the bow and framed mirrors of the Su-35 (its models stay byte-identical), `glass_faces.gd` the reading of printed scales, `viper_systems.gd` a fuel reserve per jet, `stroke.gd` seven more Russian letters. The plain MiG-29 dashboard was removed.
- Checks: `tests/fulcrum_cockpit.gd` passes (scales, sight, pages, start-up, mirrors, no gaps); rendered views at noon, night, dogfight, damage, landing and start-up compared with the pictures; `flanker_cockpit`, `tomcat_cockpit`, `cockpit_kit` and `cockpit_systems` pass. Frame time equals that of the Su-35 in the same run (30.2 to 31.8 ms against 31.8 to 33.1 ms, with another program using the graphics card).
- Full suite: 260 of 260 passed on 71fec00. Commits: c05aa78 (models), 71fec00 (station, tests), 379708c (documentation). Native assessment over the branch: medium, under_budget, no review due.
