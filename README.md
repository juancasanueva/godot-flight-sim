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
| 1 / 2 / 3 / 4 / 5 | Golden Gate, Downtown, Pacific approach, Above the clouds or Bridge pass |
| Left / Right or A / D | Bank and turn; release to level out |
| Down / Up | Pull up / dive |
| Q / E | Turn left / right without banking |
| W / S | Increase / decrease throttle; the bar below speed shows the setting |
| C | Cycle close chase, distant chase and unobstructed forward view |
| V | Toggle a side tracking shot; press again to return to the previous view |
| Right mouse drag | Look around; release to recenter |
| T | Cycle sunrise, daylight, sunset and night |
| F | Toggle the moving fog bank in the Golden Gate |
| I | Switch between the fictional instrument panel and the previous view |
| H / F11 | Toggle instruments / fullscreen |
| R | Restart the current route |

The compass shows heading in degrees. Speed is in knots; altitude is in feet
above sea level. The low-altitude warning uses terrain clearance.

For a clean profile shot, start route **4**, press **Space**, then **V** and
**H**. Change the sun with **T**. The lighting presets use the same cloud
field for the sky, the view down through gaps, and broad shadows on the
hills and Pacific.

[Downtown in flight](docs/downtown.png) · [Above the clouds](docs/clouds.png)

[Low bridge pass](docs/marine.png) · [City lights](docs/night.png) · [Instrument panel](docs/instruments.png)

## What is simulated

- [Blender MCP artwork](models/README.md): original unarmed jet and Golden Gate
  Bridge, with a fictional livery.
- [Geographic data and credits](scenery/README.md): Mapzen elevation and USGS
  orthoimagery covering roughly 38.6 km square. The [city](scenery/buildings/README.md)
  uses 162,036 simplified historical DataSF footprints with LiDAR-derived
  heights. Landmark silhouettes, windows and rooftops are approximations,
  not current photogrammetry. The [terrain insets](scenery/terrain/README.md)
  add ~1.89 m/texel detail around Marin, the Presidio and downtown; the
  local Golden Gate relief is sampled at ~3.77 m, with a coarser ~30 m
  grid elsewhere. Groves follow aerial canopy color.
- [Street lights](scenery/lights/README.md) follow DataSF road centerlines.
  At night, floor-by-floor window lights blend into average brightness in the
  distance. The moon, stars, weather presets and illumination are artistic.
- Moving [boats and bridge traffic](scenery/harbor/README.md) are visual only.
  Water motion does not change the collision plane. The chase camera reacts to
  speed and bank, with wind noise, exhaust shimmer and fading wingtip vapor.
- The sky integrates single scattering through exponential molecular and aerosol
  density layers. Moving clouds use a ray-marched density field; a second pass
  shows their tops from altitude. Sun direction drives the sky, shadows and
  ocean highlights. The model approximates weather, not live conditions.
- Flights start airborne. The simplified controls self-level and maintain a
  minimum speed. The [instrument panel](flight/cockpit/README.md) reflects the
  arcade simulation, not real avionics. There is no takeoff or landing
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

To inspect the new views, use **5** for the low pass, **F** to compare clear
air, or **2** then **T** three times from sunrise for night. Use **I** to see
the gauges. To run the additional checks and fixed-route benchmark:

```sh
for check in relief harbor cockpit lighting living; do
  godot --headless -s "tests/$check.gd" || exit 1
done
BAY_CAPTURE="$(mktemp -d)" godot --fixed-fps 60 --audio-driver Dummy -s tests/living.gd
godot --disable-vsync --fixed-fps 60 --audio-driver Dummy -s tests/flyby.gd
```

The benchmark uses a 1280×720 TAA viewport and reports wall-clock time per
rendered frame (24 warm-up frames, 150 samples). It samples fixed positions
18 m apart along the low pass, not a real-time simulation of airspeed.
