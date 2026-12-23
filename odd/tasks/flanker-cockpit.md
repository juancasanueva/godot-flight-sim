# Flanker cockpit: a working Su-35S pilot's seat

Objective: replace the simple Su-35 dashboard (id `Flanker`) with a modelled, working cockpit at the level of the F-15EX's and the F-14A's. Branch `feat/flanker-cockpit`, base `86796c7`, delivery ask-on-risk (nothing is pushed without a request).
Tests: `godot --headless --path . -s tests/<name>.gd`; the full suite is `python3 -u tests/run.py`. Heavy jobs run under a 7 GB memory cap.

## Specs

- S1. "now lets do the Su35. Here are some pictures but have a look if you can find a DCS manual [three pictures]" The cockpit follows the pictures by viewing angle: one round blue canopy bow with bolts whose feet widen into the sills ("look at this frame. It has mirrors and bolts"), with three unfolded live mirrors, one over the crown and one down each side ("they shiukd be ike this more or less", with a picture); the default view shows the top one ("can we move the view a bit up so that by default, the top rearview mirror is seen?"); a wide head-up display between two black posts; the up-front panel with its text screen and keypad under it; the upper panel with fire buttons, standby display and caution buttons under a black-edged hood; two 15-inch displays side by side with keys on every side; a small portrait display on the left console; blue-green enamel panels; the black stick; red twin ejection loops.
- S2. "have a look if you can find a DCS manual": there is no official DCS manual of the Su-35. The official DCS Su-27 manual defines the Russian head-up display symbols; the third picture (a community DCS aircraft) defines the pages.
- S3. (assumption) Placards on the panels are in Russian, as on the aircraft; pages use the English abbreviations of the third picture; tooltips are in English. Units are metric: km/h, m, km, kg.
- S4. (assumption) The left display shows the tactical situation; the right one is split between flight instruments and engine, landing gear, hydraulic, fuel and weapon pages. Keys and clicks choose pages; the small display has its own pages.
- S5. (assumption) Head-up display symbols stay on the world; standby display, up-front panel, lamps, handles, stick and throttles follow the state of the jet.
- S6. (assumption) Start-up (`Shift+6`), clicks at any time, `J`, `-`/`=`, night lighting and night vision work as in the other modelled cockpits.
- S7. (assumption) Every other cockpit keeps its look and behaviour. Readings are indications only. Geometry and drawing are original; pictures and manual are references for shape and position.

## Tasks

- [x] T1. References and layout by angle (S1, S2) — inline
- [x] T2. Blender: canopy, panel, consoles, seat (S1, S3) — inline
- [x] T3. Pages of the large displays and the small one (S3, S4) — inline
- [x] T4. Head-up display, up-front panel, standby display, lamps, systems (S2, S5) — inline
- [x] T5. Station, switches, start-up, test (S5, S6) — inline
- [x] T6. Documentation, visual checks by day and night, frame rate, full suite (S1, S7) — inline

## Log

- L1 (2026-12-23), the request: "now lets do the Su35. Here are some pictures but have a look if you can find a DCS manual [Image: a397333419ec0696fba8b566cfd478bb-1619695496.jpg] [Image: cockpit_cfc88425-6201-43f9-9c43-b1f65408fb71-3035415021.jpg] [Image: Screen_260413_052505.png]"
- L2 Sources: the official Su-27 manual (digitalcombatsimulator.com, pages 47 to 56) for head-up display symbols; the third picture for pages and placards; airforce-technology.com for the 20 by 30 degree head-up display and the two 15-inch displays.
- L3 (2026-12-23) "look at this frame. It has mirrors and bolts" [picture of the bow with folded mirrors]
- L4 (2026-12-23) "the mirrors are not correct. In the images i gave you they are folded"
- L5 (2026-12-23) [picture of a Su-30SM with three unfolded mirrors] "they shiukd be ike this more or less"
- L6 (2026-12-23) "can we move the view a bit up so that by default, the top rearview mirror is seen?" Done: `LOOK_DOWN` .22 to .12; the displays stay whole in view.
- L7 Checks: `tests/flanker_cockpit.gd` OK; rendered views at noon, night, landing, dogfight and hurt compared with the pictures; frame time 15.7 ms against 15.6 ms for the F-14A at 1080p. Push lights and enamel darkened after comparison (sunlit words looked lit).
- L8 Full suite: 259 of 259 passed on 4264d39. The start-up was watched step by step. Afterwards four buried ribs that showed through each side wall were removed from the canopy model; `flanker_cockpit` and `cockpit_kit` passed again.
- L9 Commits: 93ea7a1 (models), 4264d39 (station, pages, test), 8229101 (documentation), then the fix of the walls. Native assessment over the branch: medium, under_budget, no review due.
- L10 (2026-12-23) "We can see through the cockpit there" [screenshot: the slot under the left edge of the hood and both ears beside the displays]. A wall behind the panel closes them. The new grid of rays in `tests/flanker_cockpit.gd` counts only faces turned to the pilot: 37 open spots on the old model, none now.
