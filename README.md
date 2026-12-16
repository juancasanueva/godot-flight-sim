# Bay Flight

An offline, arcade-style San Francisco free flight built with Godot 4.8 Forward+.
The starting view is live, not a prerender.

![Golden Gate at sunrise](docs/sunrise.png)

## Run

Open `project.godot` in Godot 4.8 and press **F5**, or run from the project root:

```sh
godot --headless --import
godot
```

Use a desktop GPU with Forward+ support. The first import processes the bundled
meshes and imagery. Blender, a map account and a network connection are not
needed to play.

## Controls

| Key | Flight control |
| --- | --- |
| Space / Enter / Esc | Start, pause, resume or retry |
| 1 / 2 / 3 / 4 | Golden Gate, Downtown, Pacific approach or Above the clouds |
| Left / Right or A / D | Bank and turn; release to level out |
| Down / Up | Pull up / dive |
| Q / E | Turn left / right without banking |
| W / S | Increase / decrease throttle; the bar below speed shows the setting |
| C | Cycle close chase, distant chase and unobstructed forward view |
| V | Toggle a side tracking shot; press again to return to the previous view |
| Right mouse drag | Look around; release to recenter |
| T | Cycle sunrise, daylight and sunset |
| H / F11 | Toggle instruments / fullscreen |
| R | Restart the current route |

The compass shows heading in degrees. Speed is in knots; altitude is in feet
above sea level. The low-altitude warning uses terrain clearance.

For a clean profile shot, start route **4**, press **Space**, then **V** and
**H**. Change the sun with **T**. The lighting presets use the same cloud
field for the sky, the view down through gaps, and broad shadows on the
hills and Pacific.

[Downtown in flight](docs/downtown.png) · [Above the clouds](docs/clouds.png)

## What is simulated

- [Blender MCP artwork](models/README.md): original unarmed jet and Golden Gate
  Bridge, with a fictional livery.
- [Geographic data and credits](scenery/README.md): Mapzen elevation and USGS
  orthoimagery covering roughly 38.6 km square. The [city](scenery/buildings/README.md)
  uses 162,036 simplified historical DataSF footprints with LiDAR-derived
  heights. Landmark silhouettes, windows and rooftops are approximations,
  not current photogrammetry. The [terrain insets](scenery/terrain/README.md)
  add ~1.89 m/texel detail around Marin, the Presidio and downtown; the
  elevation grid is still ~30 m. Groves follow aerial canopy color.
- The sky integrates single scattering through exponential molecular and aerosol
  density layers. Moving clouds use a ray-marched density field; a second pass
  shows their tops from altitude. Sun direction drives the sky, shadows and
  ocean highlights. The model approximates weather, not live conditions.
- Flights start airborne. The simplified controls self-level and maintain a
  minimum speed. There is no cockpit instrumentation, takeoff or landing
  simulation. Terrain, water, building footprints, the bridge deck and main towers
  trigger contact; thin cables and trees do not. Flight stops before the
  scenery boundary or above 5,800 m.

## Verification

After import, run `godot --headless -s tests/flight.gd` for motion and
`godot --headless -s tests/scene.gd` for routes, elevation, camera modes,
lighting, contact and recovery. Run `godot --headless -s tests/buildings.gd`
and `godot --headless -s tests/terrain.gd` for landmark contact and texture
coverage. To capture the rendered views with a GPU:

```sh
BAY_CAPTURE="$(mktemp -d)" godot --fixed-fps 60 --audio-driver Dummy -s tests/scene.gd
```
