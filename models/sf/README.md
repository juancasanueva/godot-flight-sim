# San Francisco landmark kits

The tracked GLB files are ready for Godot 4.8; Blender is not needed to play.

| Kit | Contents |
| --- | --- |
| `downtown.glb` | 24 models: Salesforce Tower and Transit Center, the Transamerica Pyramid, 555 California, Millennium Tower, the hotels of Nob Hill, SFMOMA, the Ferry Building, Chase Center and Oracle Park |
| `monuments.glb` | 27 models: City Hall, the Palace of Fine Arts, Coit Tower, Grace Cathedral, Mission Dolores, the Painted Ladies, the museums and windmill of Golden Gate Park, Sutro Tower, Fort Point and Alcatraz |
| `bay.glb` | 15 models: Sather Tower, downtown Oakland, the Coliseum, the Oakland temple, the Claremont, USS Hornet, the ships of Hyde Street and Pier 45, and the SkyStar wheel |
| `life.glb` | 13 models: a cable car, three historic streetcars, Muni Metro, BART and Caltrain cars, track, viaducts, and the sea lions of Pier 39 with their rafts |
| `../gate.glb` | The Golden Gate Bridge: art-deco towers, cables, stiffening trusses, pylons, the arch over Fort Point and the approach viaducts |

This is original, stylized flight-scale artwork, shaped after published
dimensions and mapped outlines. It is not a survey of the buildings.

## How a kit reaches the game

- The builders are shared with [New York](../nyc/README.md), and so is the
  meaning of the material names. A model is drawn in metres, X along its
  heading and Y to the left of it.
- `scenery/sf/landmarks/reserves.gd` gives each model its position, heading and
  cleared ground. **Bake the survey again after changing it.**
- `scenery/sf/landmarks/landmarks.gd` places the models and turns the `solids`,
  `drums` and `ramps` extras into contact shapes.
- The contact of the Golden Gate Bridge is analytic, in `flight/obstacles.gd`.
  Keep `_bridge` in step with `gate.py`.
- `scenery/sf/life/life.gd` moves the models of `life.glb`. They have no contact.

## Rebuild

From the project root, in a **separate disposable** factory-startup Blender 5.3:

```sh
scratch=$(mktemp -d)
bash models/sf/payload.sh downtown > "$scratch/downtown.py"
blender --background --factory-startup --python-exit-code 1 --python "$scratch/downtown.py"
godot --headless --import --path .
godot --headless --path . -s tests/sf_landmarks.gd
```

A successful run prints a `kit:` line with the object and vertex counts. If it
is missing, the script failed and the old GLB is still in place.
