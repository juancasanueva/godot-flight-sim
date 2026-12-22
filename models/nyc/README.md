# New York landmark kits

The tracked GLB files are ready for Godot 4.8. No runtime model download,
Blender installation or MCP connection is needed to play.

| Kit | Contents |
| --- | --- |
| `landmarks.glb` | Statue of Liberty, twelve bridges, the Narrows interchange, lighting and a sedan |
| `midtown.glb` | 28 models, from the Empire State and Chrysler buildings to Hudson Yards and the Guggenheim |
| `downtown.glb` | 16 models: the World Trade Center, the Financial District, Jersey City and Downtown Brooklyn |
| `boroughs.glb` | Stadiums, Flushing Meadows, Coney Island, two churches, Intrepid, Ellis Island, Little Island and the Hell Gate Bridge |
| `life.glb` | Ferries, water taxi, helicopter, airship, tram, subway car and elevated track |

This is original, stylized flight-scale artwork. Cable diameters and lights
are exaggerated for visibility. Bridge lengths use the same fixed Mercator
scale as `scenery/nyc/geo.gd`; deck grades approximate the local terrain.
The interchange represents selected ramps, not a complete road network.
Contact checks approximate solid landmarks, decks, main towers, arches and
ramps, not individual cables or every support. Elevated tracks, boats and
aircraft have no contact.

## How a kit reaches the game

- `kit.py` holds the shared builders. A model is drawn in metres with X
  across town and Y down town, so it lines up with the Manhattan grid.
- `scenery/nyc/landmarks/reserves.gd` gives each model its position,
  heading and cleared ground. **Bake the survey again after changing it.**
- Material names carry a recipe for `scenery/nyc/landmarks/dress.gd`:
  `NY wall|storey|bay|w|h|mirror|pane|spandrel|office` becomes a façade
  drawn window by window, `NY glow|colour|energy` lights up at night and
  `NY screen|n` is a billboard.
- Extras named `solids`, `drums` and `ramps` are the contact shapes.

Road alignments and ramp control points: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
(ODbL), via [OpenFreeMap](https://openfreemap.org/). The artist-authored
models do not embed any third-party meshes.

## Rebuild

`landmarks.py` is self-contained. The other kits are assembled from shared
parts by `payload.sh`. Run either in a **separate disposable** factory-startup
Blender 5.3 from the repository root, never in a session containing work:

```sh
scratch=$(mktemp -d)
bash models/nyc/payload.sh midtown > "$scratch/midtown.py"
blender --background --factory-startup --python-exit-code 1 --python "$scratch/midtown.py"
```

The same text can be sent as the `code` argument of Blender MCP's
`execute_blender_code`. Either way the GLB is replaced and the object and
vertex counts are printed. Names and glTF extras are required for placement,
collisions and traffic.

Let Godot reimport the GLB, then run
`godot --headless --path . -s tests/nyc_landmarks.gd`. Run it without
`--headless` too, to check changing vehicle transforms, which the headless
renderer does not retain.
