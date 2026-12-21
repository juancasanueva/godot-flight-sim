# Rio de Janeiro visuals — feat/rio-visuals
Raise Rio's visual quality. Base 21cd7de. Delivery: ask-on-risk, local work units, no publishing.
Runner: `XDG_DATA_HOME=$(mktemp -d) godot --headless --path . -s tests/<name>.gd`; renders through a scratch Wayland capture script; Blender MCP (safe mode).
## Specs
S1. “lets improve the Rio de Janeiro map... in visuals, models, textures, all you can think of. Make it stunning!” Assumed scope, from a ten-view survey: southern-hemisphere sun; steep granite domes; dense Atlantic forest; Rio building finishes; favelas and the empty northern suburbs; bespoke landmarks; beach life. Other cities must not change. Compare renders and frame time with the base.
## Tasks
- T1 S1 inline: sun position and air for Rio.
- T2 S1 inline: sculpted peaks, granite and forest ground shader.
- T3 S1 inline: tropical trees and palms.
- T4 S1 inline: facades, favelas and suburb infill.
- T5 S1 inline: Blender landmarks (Maracanã, Metropolitan Cathedral, Arcos da Lapa, Museum of Tomorrow, MAC Niterói, Rio Star, Sambadrome).
- T6 S1 inline: beaches, promenade and hang gliders.
- T7 S1: frame time, regressions, docs.
## Log
L1. 2026-12-21 lets improve the Rio de Janeiro map... in visuals, models, textures, all you can think of. Make it stunning!
L2. Baseline GPU ms at 1600 x 900: postcard 14.0, cristo 14.9, sugar 11.4, copa 18.8, ipanema 13.2, gavea 15.4, centro 15.3, maracana 18.8, norte 13.3, dusk 19.2. Findings: San Francisco sun, domes rendered as smooth green cones, sparse conifers in the rainforest, New York glass on every building, few footprints in the northern suburbs. Inline: shared bake and shaders overlap, no writer reason.
