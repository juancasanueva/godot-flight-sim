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
| 1 / 2 / 3 | Move to Golden Gate, Downtown or Pacific approach |
| Left / Right or A / D | Bank and turn; release to level out |
| Down / Up | Pull up / dive |
| Q / E | Turn left / right without banking |
| W / S | Increase / decrease throttle; the bar below speed shows the setting |
| C | Cycle close chase, distant chase and unobstructed forward view |
| Right mouse drag | Look around; release to recenter |
| T | Cycle sunrise, daylight and sunset |
| H / F11 | Toggle instruments / fullscreen |
| R | Restart the current route |

The compass shows heading in degrees. Speed is in knots; altitude is in feet
above sea level. The low-altitude warning uses terrain clearance.

## What is simulated

- [Blender MCP artwork](models/README.md): original unarmed jet and Golden Gate
  Bridge, with a fictional livery.
- [Geographic data and credits](scenery/README.md): Mapzen elevation and USGS
  orthoimagery covering roughly 38.6 km square. Buildings and trees are procedural,
  not a survey of individual addresses.
- The sky integrates single scattering through exponential molecular and aerosol
  density layers. Moving clouds use a ray-marched density field; a second pass
  shows their tops from altitude. Sun direction drives the sky, shadows and
  ocean highlights. The model approximates weather, not live conditions.
- Flights start airborne. The simplified controls self-level and maintain a
  minimum speed. There is no cockpit instrumentation, takeoff or landing
  simulation. Terrain, water, building bounds, the bridge deck and main towers
  trigger contact; thin cables and trees do not. Flight stops before the
  scenery boundary or above 5,800 m.

## Verification

After import, run `godot --headless -s tests/flight.gd` for motion and
`godot --headless -s tests/scene.gd` for routes, elevation, camera modes,
lighting, contact and recovery. To capture the rendered views with a GPU:

```sh
BAY_CAPTURE="$(mktemp -d)" godot --fixed-fps 60 --audio-driver Dummy -s tests/scene.gd
```
