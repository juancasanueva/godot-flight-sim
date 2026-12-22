# New York visuals — feat/nyc-visuals
Raise the visual quality of New York. Base d1bed35. Delivery: ask-on-risk, local work units, no publishing.
Runner: `XDG_DATA_HOME=$(mktemp -d) godot --headless --path . -s tests/<name>.gd`; heavy jobs one at a time in a 7 GB systemd scope; renders through a scratch Wayland capture script.
## Specs
S1. “lets improve the NY map... in visuals, models, textures, all you can think of. Make it stunning!” Assumed scope, from a thirteen-view survey: New York's own architecture (brownstones, tenements, prewar brick, setback towers, curtain walls, water towers); a clean harbour edge with bulkheads and piers; leafy parks and street trees; bespoke landmarks and the missing bridges; Times Square, harbour, river, air and night life. Other cities must not change: they share the New York survey, block and city code. Compare renders and frame time with the base.
## Tasks
- [x] T1 S1 inline: survey, setbacks, roofs, facades, no undrawn solid buildings.
- [x] T2 S1 inline: shoreline, bulkheads, piers, harbour water.
- [x] T3 S1 inline: park and street trees, ground.
- [x] T4 S1 inline: Blender landmarks and missing bridges.
- [x] T5 S1 inline: Times Square, harbour, river, air and night life.
- [x] T6 S1: frame time, regressions, docs.
## Log
L1. 2026-12-22 lets improve the NY map... in visuals, models, textures, all you can think of. Make it stunning!
L2. Baseline GPU ms at 1600 x 900: midtown 12.9, battery 12.3, liberty 12.6, bbridge 12.9, cpark 14.5, times 13.6, chrysler 13.5, village 13.2, brooklyn 13.5, hudson 12.3, wide 16.2, dusk 13.4, night 12.7. Findings: every building is one of two window grids on a box, no setbacks, water towers or brick; sawtooth shoreline without piers; dark conifers in Central Park; surf in the harbour; eleven landmarks; noisy window bands at night. Inline: shared bake and shaders overlap, no writer reason.
L3. T1–T3: New York survey, block and city classes over the shared base (`scenery/nyc/city`): seven finishes, setbacks, parapets and rooftop fittings; shoreline as a signed distance field with bulkheads, riprap, marsh and piles; 1.8 M street and park trees. Shared code gained optional hooks only.
L4. T4: 56 landmark models in four Blender kits plus six new bridges; `reserves.gd` is the one list of sites shared by survey and runtime. Removed the unbuilt 2 World Trade Center and the old towers of `landmarks.py`. The Hudson above Spuyten Duyvil is tagged as a lake in the source: treated as river by its id.
L5. T5: fleet of sixteen, three helicopters, airship, tram, 402 km of elevated track with 100 trains (two lines cross the Williamsburg and Hell Gate bridges), Times Square panels on mapped walls, yellow cabs.
L6. T6: 236 test scripts pass; `jfk_clearance`, `nyc_flight`, `nyc_harbor`, `nyc_landmarks` and `nyc_terrain` were updated for the split pack, the new fleet and the moved towers. GPU ms after: midtown 16.2, battery 14.7, liberty 13.9, bbridge 15.4, cpark 17.9, times 17.1, chrysler 15.0, village 16.2, brooklyn 17.5, hudson 15.9, wide 19.9, dusk 17.5, night 17.2. The cost is in the building façades; city life measures within noise on the GPU and 0.7 ms on the CPU with bridge traffic.
L7. Native review of the kits (e410aef) approved without blocking findings. Follow-up from its advisories: contact on the Hell Gate towers and arch (RED then GREEN in `nyc_landmarks`), documented contact shapes and extras, no dead code.
