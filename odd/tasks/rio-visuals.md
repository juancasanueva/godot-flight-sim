# Rio de Janeiro visuals — feat/rio-visuals
Raise Rio's visual quality. Base 21cd7de. Delivery: ask-on-risk, local work units, no publishing.
Runner: `XDG_DATA_HOME=$(mktemp -d) godot --headless --path . -s tests/<name>.gd`; renders through a scratch Wayland capture script; Blender MCP (safe mode).
## Specs
S1. “lets improve the Rio de Janeiro map... in visuals, models, textures, all you can think of. Make it stunning!” Assumed scope, from a ten-view survey: southern-hemisphere sun; steep granite domes; dense Atlantic forest; Rio building finishes; favelas and the empty northern suburbs; bespoke landmarks; beach life. Other cities must not change. Compare renders and frame time with the base.
## Tasks
- T1 S1 inline: sun position and air for Rio. — done 4f283af
- T2 S1 inline: sculpted peaks, granite and forest ground shader. — done 148c9de
- T3 S1 inline: tropical trees and palms. — done 148c9de
- T4 S1 inline: facades, favelas and suburb infill. — done 570ae75
- T5 S1 inline: Blender landmarks (Maracanã, Metropolitan Cathedral, Arcos da Lapa, Museum of Tomorrow, MAC Niterói, Rio Star, Sambadrome). — done 85ee429
- T6 S1 inline: beaches, promenade and hang gliders. — done ad632f7
- T7 S1: frame time, regressions, docs. — done 570ae75
## Log
L1. 2026-12-21 lets improve the Rio de Janeiro map... in visuals, models, textures, all you can think of. Make it stunning!
L2. Baseline GPU ms at 1600 x 900: postcard 14.0, cristo 14.9, sugar 11.4, copa 18.8, ipanema 13.2, gavea 15.4, centro 15.3, maracana 18.8, norte 13.3, dusk 19.2. Findings: San Francisco sun, domes rendered as smooth green cones, sparse conifers in the rainforest, New York glass on every building, few footprints in the northern suburbs. Inline: shared bake and shaders overlap, no writer reason.
L3. 2026-12-22 User: "the machine is running out of memory.. what are you doing?" Each of the 576 surveys loaded its own 108 MB photo (about 60 GB); systemd-oomd killed the session twice. One shared photo: peak 1 GB.
L4. 2026-12-22 User: "carry on with the memory limit in place". Heavy jobs run one at a time in a 7 GB systemd scope.
L5. Evidence: 62/62 shared tests plus rio_city, rio_peaks, rio_sky and city_roads pass. wonders.glb and shore.glb built through Blender MCP; the rim's contact box was then removed from the GLB extras to match wonders.py. The extended rio_landmarks test found the upper wheel had no contact; fixed.
L6. GPU ms at 1600 x 900, before to after: postcard 14.0/16.3, cristo 14.9/18.5, sugar 11.4/15.6, copa 18.8/19.3, ipanema 13.2/15.7, gavea 15.4/14.8, centro 15.3/18.2, maracana 18.8/16.7, norte 13.3/15.7, dusk 19.2/17.3. Heaviest district views 23 to 24.
L7. Review assess 21cd7de..570ae75: medium, not due (under_budget). Not pushed.
L8. Open, not in scope: the shared 128,000 vertex budget leaves solid but undrawn buildings in Cape Town (66,431), New York (253,984) and Paris (59,721). Cape was not rebaked after its plot helpers were extracted.
