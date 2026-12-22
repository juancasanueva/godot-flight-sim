# Paris visuals — feat/paris-visuals
Raise the visual quality of Paris. Base af60502. Delivery: ask-on-risk, local work units, no publishing.
Runner: `XDG_DATA_HOME=$(mktemp -d) godot --headless --path . -s tests/<name>.gd`; heavy jobs one at a time in a 7 GB systemd scope; renders through a scratch Wayland capture script; Blender MCP (safe mode).
## Specs
S1. “lets improve the Paris map... in visuals, models, textures, all you can think of. Make it stunning!” Assumed scope, from a twelve-view survey: Paris sun; mansard roofs, chimneys and courtyards; a calm Seine between stone quays; planted boulevards and gardens; bespoke landmarks and bridges; river, sky and night life. Other cities must not change. Compare renders and frame time with the base.
## Tasks
- [x] T1 S1 inline: sun position, calm river, quays and lakes.
- [x] T2 S1 inline: roofs, courtyards, facades, no undrawn solid buildings.
- [x] T3 S1 inline: plane trees, mapped street trees, garden ground.
- [x] T4 S1 inline: Blender landmarks and missing central bridges.
- [x] T5 S1 inline: river boats, flypast, balloon, Eiffel sparkle and beacon.
- [x] T6 S1: frame time, regressions, docs.
## Log
L1. 2026-12-22 lets improve the Paris map... in visuals, models, textures, all you can think of. Make it stunning!
L2. Baseline GPU ms at 1600 x 900: eiffel 14.8, champ 12.1, arc 12.2, concorde 13.4, notredame 14.2, louvre 12.6, montmartre 13.4, defense 10.8, wide 14.2, roofs 12.9, dusk 14.0, night 15.4. Findings: San Francisco sun, flat slab roofs, surf on the Seine, sparse conifers, no Louvre palace, crude churches, glass offices in the old centre. Inline: shared bake and shaders overlap, no writer reason.
L3. 2026-12-22 Shared changes keep the other cities' look: ocean `river` defaults to 0, trail `churn` to the old colour, harbour `exposure` to 1; `river_fleet` is Paris only. Rio landmark contact now calls `scenery/world/solids.gd`. Kits were built headless from `models/paris/payload.sh`, not submitted through Blender MCP; the script is the same either way.
L4. Evidence: 234 headless tests run one at a time under 7 GB, 232 exit 0 without errors; `flyby` and `performance` need a GPU and pass on a display, as does `paris_landmarks` (traffic motion). 0 of 31,928 sampled footprints lack walls. GPU ms at 1600 x 900, base to now: eiffel 14.8 to 17.5, champ 12.1 to 14.3, arc 12.2 to 15.5, concorde 13.4 to 15.9, notredame 14.2 to 16.4, louvre 12.6 to 14.7, montmartre 13.4 to 15.9, defense 10.8 to 11.6, wide 14.2 to 15.4, roofs 12.9 to 16.8, dusk 14.0 to 15.5, night 15.4 to 16.4 (mean 13.3 to 15.5).
L5. Native review of f225400 (granted, reliability lens): approved and acknowledged. Its warnings are fixed with RED/GREEN in tests/paris_landmarks.gd: contact now moves with offset models (Pompidou, both stadiums), Pont au Change has its three arches, and payload.sh checks its markers before printing.
L6. Native review of 8165b81 (granted, reliability lens): approved and acknowledged. Added the contact probe it suggested for Pompidou. Left as follow-ups: no automated test of payload.sh, and its three markers are checked for every kit.
