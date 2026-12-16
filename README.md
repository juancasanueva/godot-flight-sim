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
| 6 / 7 | SFO departure / approach |
| 8 / 9 | Alcatraz / Bay Bridge |
| Left / Right or A / D | Bank and turn; release to level out |
| Down / Up | Pull up / dive |
| Q / E | Turn left / right without banking |
| W / S | Increase / decrease throttle; the bar below speed shows the setting |
| C | Cycle close chase, distant chase and unobstructed forward view |
| V | Toggle a side tracking shot; press again to return to the previous view |
| Right mouse drag | Look around; release to recenter |
| T | Jump to sunrise, daylight, sunset or night |
| Y | Start or stop the continuous four-minute day/night cycle |
| [ / ] | Step the clock back / forward 15 minutes and stop the cycle |
| B | Switch between fair skies, rain and thunderstorms (flashing lightning) |
| F | Toggle the moving fog bank in the Golden Gate |
| I | Toggle the 3D cockpit; drag the right mouse button to look around |
| G | Toggle automatic flyby cameras during flight |
| L | Replay up to the last 20 seconds of this flight; L or Esc returns to the live aircraft |
| P | Enter or leave photo mode; Esc also returns |
| H / F11 | Toggle instruments / fullscreen |
| R | Restart the current route |

The compass shows heading in degrees. Speed is in knots; altitude is in feet
above sea level. The low-altitude warning uses terrain clearance.

**Runway game:** On route **6**, start and hold **W** and **Down** to accelerate
and lift off. On route **7**, hold **S** from the start to follow the assisted
arcade descent and brake to a stop. Steer or accelerate to cancel assistance.
The field also accepts gentle manual touchdowns. See [SFO](scenery/airport/README.md).

**Photo mode:** Drag the right mouse button to orbit. The wheel or **+ / −**
changes focal length (15–135 mm). Use **[ / ]** for time, **B** for weather
and **F** for fog. Press **J** to save an overlay-free PNG in the Godot
user-data folder (`user://`, normally `~/.local/share/godot/app_userdata/Bay Flight/`
on Linux). Changes to time and weather remain after exiting.

**Replay:** The game records the aircraft trajectory in memory, not a video.
Playback uses new camera cuts. Photo mode and replay suspend live flight;
weather, traffic and other scenery animations continue. Changing routes or
restarting clears the replay.

For a clean profile shot, start route **4**, press **Space**, then **V** and
**H**. Change the sun with **T**. The lighting presets use the same cloud
field for the sky, the view down through gaps, and broad shadows on the
hills and Pacific.

[Downtown in flight](docs/downtown.png) · [Above the clouds](docs/clouds.png)

[Low bridge pass](docs/marine.png) · [City lights](docs/night.png) · [Instrument panel](docs/instruments.png)

[3D cockpit](docs/interior.png) · [Bay Bridge](docs/span.png) · [Thunderstorm](docs/storm.png) · [SFO at night](docs/approach_night.png)

## What is simulated

- [Blender MCP artwork](models/README.md): original unarmed jet and Golden Gate
  Bridge, with a fictional livery.
- [Geographic data and credits](scenery/README.md): Mapzen elevation and USGS
  orthoimagery covering roughly 38.6 × 54.1 km including the southern extension. The [city](scenery/buildings/README.md)
  uses 162,036 simplified historical DataSF footprints with LiDAR-derived
  heights. Landmark silhouettes, windows and rooftops are approximations,
  not current photogrammetry. The [terrain insets](scenery/terrain/README.md)
  add ~1.89 m/texel detail around Marin, the Presidio and downtown; the
  local Golden Gate relief is sampled at ~3.77 m, with a coarser ~30 m
  grid elsewhere. Groves follow aerial canopy color.
- [Waterfront](scenery/waterfront/README.md): Alcatraz, the Bay Bridge,
  Ferry Building, piers, marinas, port cranes and moving road traffic.
- [Street lights](scenery/lights/README.md) follow DataSF road centerlines.
  At night, floor-by-floor window lights blend into average brightness in the
  distance. The moon, stars, weather presets and illumination are artistic.
- Moving [boats and bridge traffic](scenery/harbor/README.md) are visual only.
  Water motion does not change the collision plane. The chase camera reacts to
  speed and bank, with wind noise, exhaust shimmer and fading wingtip vapor.
- The sky integrates single scattering through exponential molecular and aerosol
  density layers. Two moving cloud decks share a [weather system](sky/README.md) with sun shafts, rain and lightning. A second pass
  shows their tops from altitude. Sun direction drives the sky, shadows and
  ocean highlights. The model approximates weather, not live conditions.
- Most flights start airborne. The simplified controls self-level and maintain a
  minimum speed. The [instrument panel](flight/cockpit/README.md) reflects the
  arcade simulation, not real avionics. Terrain, water, building footprints,
  major waterfront structures, the bridge deck and main towers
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
for check in relief harbor cockpit lighting living waterfront weather airframe airport runway cinema pacific; do
  godot --headless -s "tests/$check.gd" || exit 1
done
BAY_CAPTURE="$(mktemp -d)" godot --fixed-fps 60 --audio-driver Dummy -s tests/living.gd
BAY_CAPTURE="$(mktemp -d)" godot --fixed-fps 60 --audio-driver Dummy -s tests/pacific.gd
XDG_DATA_HOME="$(mktemp -d)" BAY_TEST_PHOTO=1 godot --fixed-fps 60 --audio-driver Dummy -s tests/cinema.gd
godot --disable-vsync --fixed-fps 60 --audio-driver Dummy -s tests/flyby.gd
godot --disable-vsync --fixed-fps 60 --audio-driver Dummy -s tests/performance.gd
```

Both benchmarks use a 1280×720 TAA viewport and report wall-clock time per
rendered frame (24 warm-up frames, 150 samples). The Golden Gate pass samples every
18 m; the downtown and SFO passes sample every 13 m. They compare rendering
costs, not real-time simulation of airspeed. The automated photo save check
above uses an empty Linux data folder to avoid counting existing photos.
