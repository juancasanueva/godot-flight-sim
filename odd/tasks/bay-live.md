# Bay Live — aircraft, hangar and Bay presentation
Branch feat/bay-live from a148d88; local work units, ask-on-risk for publishing. Forecast ~1500 authored lines. Godot 4.8 headless tests and Vulkan captures/benchmark.
## Specs
S1 “Individual 3D cockpits” — “distinct interiors for all four aircraft.” “Unique engine sounds” — “different startup, idle, acceleration and flyby audio.” Check switching and audio synthesis.
S2 “Improved exhaust effects” — “heat distortion, animated flames and reflected light.” “Dynamic condensation” — “vapor responding to humidity and maneuvers.” Check visual weather response.
S3 “Persistent customization” — “remember each aircraft's paint and cosmetic configuration between sessions.” Test restart, switching, old settings.
S4 “Opening and closing canopies.” “Ground crew, maintenance vehicles and animated equipment.” “Aircraft-specific startup cinematics.” “Configurable lighting and photography mode.” Check in hangar and on departure.
S5 “Higher-resolution satellite terrain and distant mountains.” “Volumetric clouds with more natural shadows and silver linings.” “cloud rendering optimization to improve smoothness without sacrificing detail.” Check imagery/terrain detail and benchmark cloud deck. Local data only unless explicitly authorized; distinguish rendering improvements from new survey data.
S6 “Dynamic ocean waves, whitecaps and coastal foam.” “Moving ships, civilian aircraft and denser road traffic.” “More realistic nighttime city illumination.” Check motion, night and coast.
## Tasks
- T1 S1–2 delegated, aircraft visuals/audio, verified c6e8650; medium, under budget, covered by the first review
- T2 S5 delegated, atmosphere and terrain, verified b294a6e; high, approved and acknowledged
- T3 S6 delegated, water and moving city, verified 16e8d12; high, approved and acknowledged
- T4 S4 inline, hangar, verified b640c4c; medium, under budget, covered by the first review
- T5 S3 inline, personalisation and integration, verified d78b620; medium, under budget, covered by the first review
## Log
L1 Go ahead and implement all of them
L2 2026-12-16: Applies to the preceding suggestions quoted above. Independent disjoint runtime areas justify parallel writers, parent owns shared main, hangar, settings, root README, git and integration. No publication. No real-world systems or flight-physics changes.
L3 All five new test scripts showed expected failures before implementation then passed. Initial full suite 52/53: encore replay vessel height differed by .012373 m after weather change. Synchronised storm changes immediately; same probe now (0,0,0), encore, city_live, sky_live, weather pass.
L4 2026-12-16 Vulkan Ultra 994×1093 actual, 100%, 180 frames: cloud median/p95 40.02/49.96 → 37.41/46.47 ms, same settings. Captured four dashboards, sunset/blue hour, clean photo, coast, clouds, night, storm. Local aerial pages reach farther, no new imagery fetched. Risk item 3: shared harbor lighting and cloud helpers also used by waterfront and canopy.
L5 T1 c6e8650 456 lines (shared aircraft changes with tests and documentation kept together). Isolated aircraft_live, cockpit, airflow, pilot and showflight passed. Independent verification found no blockers for S1–6. Added verified legacy/cancel and shared daylight probes to the tests.
L6 T4 b640c4c 306 lines; studio and showroom passed. Vulkan saved the label-free PNG and checked all departure poses.
L7 T5 d78b620 176 lines; fleet, loadout, settings passed. Verified four saved paints across separate Godot processes. 53/53 headless checks passed including targeted replay rerun. GPU-only flyby and performance scripts not run; used integrated four-route benchmark instead.
L8 T2 b294a6e 258 lines; sky_live, sky, terrain passed. 1196 cumulative lines. Risk item 3 escalated: reflections also use cloud helper. Pending native consent. T3 remains tested locally: city_live and waterfront passed and replay fix verified, shared harbor paint requires item 3 assessment at commit.
L9 2026-12-16: User chose “1” for T2. Native review approved through b294a6e; acknowledgment consumed authority, six nonblocking advisories on fleet settings/tests. T3 16e8d12 346 lines, total 1542. Item 3: harbor lighting shared with district and waterfront. Separate review due.
L10 User chose “1” for T3. Native review approved 16e8d12 and the acknowledgment consumed the pending authority. Four informational findings (three warnings and one suggestion) on documentation, the freeway shader, harbor motion and its test; no blockers or corrections. All five work units are local, with no push or merge. Source imagery remains unchanged.
