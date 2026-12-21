# Cape Town visuals and UCT — feat/cape-visuals
Raise Cape Town's visual quality and add the University of Cape Town. Base 796bef0. Delivery: ask-on-risk, local work units, no publishing.
Runner: `godot --headless --path . -s tests/<name>.gd`; renders through a scratch Wayland capture script; Blender MCP (safe mode).
## Specs
S1. “lets improve the Cape Town map... in visuals, models, textures, all you can think of.” Assumed scope, from a ten-view survey: southern-hemisphere sun and clearer air; sandstone cliffs and ground detail; Cape building finishes; houses on the empty Cape Flats; harbour landmarks; the tablecloth cloud. Other cities must not change. Check renders before/after and frame time.
S2. “Also, make a 3d model of University of Cape Town using blender” Build Upper Campus through Blender MCP from its mapped footprints, sited on the slope, with contact.
S3. “start the game while you work” Run from a snapshot so edits cannot disturb the session.
## Tasks
- T1 S1 inline: sun position and clear air for Cape Town. Done d05aa6c.
- T2 S1 inline: terrain shader with sandstone, fynbos and urban ground. Done 1f2d020.
- T3 S1 inline: building palette, Bo-Kaap and residential infill bake. Done a85f024.
- T4 S2 inline: UCT model, siting, contact. Done 03293c5.
- T5 S1 inline: harbour landmarks and container terminal. Done 20737ac.
- T6 S1 inline: tablecloth cloud. Done, commit "feat(cape): pour the tablecloth cloud over Table Mountain".
- T7 S1–S3: frame time, regressions, docs. Done, same commit as T6.
## Log
L1. 2026-12-21 lets improve the Cape Town map... in visuals, models, textures, all you can think of. Also, make a 3d model of University of Cape Town using blender
L2. 2026-12-21 “start the game while you work” — launched from ~/.cache/bay-flight-play.
L3. Survey findings: sky uses San Francisco's latitude in every city, so the sun crosses the south and Table Mountain's north face is in shade. OSM has few footprints on the Cape Flats. 31.7 m relief and 10 m imagery blur the cliffs. New York glass palette on every building. Sites without a high-risk item: inline, no writer reason (shared shaders and bake overlap).
L4. T4: 41 mapped buildings plus the hall, 77,894 vertices. Six hall columns come from a 2004 UCT News article; roofs, colours, storeys and elevations are estimates.
L5. T3 and T5: 713,035 building parts, about 248,000 mapped and the rest infill. blocks.res grew from 20.6 to about 32.5 MB. Crane counts and waterfront details are estimates.
L6. T6: ray-marched sheet over a 96 x 72 relief map, driven by the weather clock. Fair weather only, from midday to evening. No contact and no lift.
L7. T7 frame time, GPU ms at 1600 x 900 at 796bef0 and now: bowl 13.2/16.0, cbd 13.2/15.4, street 15.8/17.9, tablemtn 16.1/20.6, plateau 12.5/17.4, campsbay 17.3/19.1, flats 11.9/17.2, harbour 10.3/11.2, UCT 16.0/20.5, dusk 11.7/13.9. Baseline lacked the ignored local aircraft models.
L8. T7 other cities: New York renders differ from the baseline by 0.19-0.44 % RMSE, against 0.23-0.48 % between two baseline runs.
L9. cape_navigation and cape_flight fail against a user profile saved in Online mode, and pass with a clean XDG_DATA_HOME. Run the tests with a clean profile.
L10. T7 regressions: ten Cape, sky and destination tests plus 62 shared and other-city tests exit 0 with no errors. The 62, cape_navigation, cape_flight and the last cape_sky run used clean profiles. The rest of tests/ was not run.
L11. Review assessment from 796bef0 over all commits: risk medium, review_due false (under_budget). No review started; the boundary stays at 796bef0.
