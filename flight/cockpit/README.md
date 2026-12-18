# Cockpit view

Press **I** in flight to enter the cockpit. Look around to see the side panels
and lower console. **H** hides the entire interior, including the canopy.

The F-16C and Barak II share a Blender cockpit with an unobstructed bubble
canopy, without a front frame or rear-view mirrors. Hold the right mouse
button and look down to see the compass and pedals, left for the throttle
or right for the side stick.

The Hornet puts the radar and map
screens in raised pods, the Eagle II uses digital tapes across a glass strip,
and the Strike Eagle has stepped shades and brass-rimmed instruments.
The Tomcat uses a sea-gray panel with large ivory-rimmed dials.
The Su-35 pairs four digital displays with a teal instrument panel.
All 15 jets share the same controls, with their own instrument mounts,
console hardware and finishes. These are game interiors, not full systems simulations.

## Guided start

Press **Shift+6** in the hangar or during normal play to start parked at SFO.
Click the highlighted switch or use its number:

1. **BATT** connects the battery.
2. **AVIO** powers up the displays.
3. **START** spins up the engine. Wait for **IDLE**.
4. **BRAKE** releases the parking brake and returns you to the pilot view.

Hold **W** to accelerate and pull back with **↓** to take off.
**Esc** cancels the checklist and returns to a normal SFO departure.
The usual **6** shortcut skips the procedure.

## In flight

**Shift+I** opens the switch panel. The jet keeps flying. Mouse steering
and firing are disabled while you click. **Esc** returns to the pilot view.

| Switch | Action |
| --- | --- |
| 5 RADAR | Switch between the live sweep and standby |
| 6 RANGE | Cycle radar and map scale through 5, 10, 20 and 40 km |
| 7 FLOOD | Cycle night lighting through high, dim and off |
| 8 NVG | Toggle night vision, also available with **Shift+N** in pilot view |

The left display is heading-up: straight ahead is always at the top.
Mint contacts are traffic, cyan contacts are wingmen, and amber contacts
are range targets. A ring marks your lock. The right display is north-up
and shows your position, landmarks and course guidance. On jets with a
canopy bow, the mirrors show the view behind you even when you look around.

In the F-16C the green HUD shows speed, altitude, heading and pitch. The
airspeed indicator and altimeter sit below the keypad, with the attitude
indicator and compass underneath. The data display shows heading, guidance,
range and arm status. Radio frequencies, auxiliary gauges and most switches
are decoration. Use **Shift+I** for the interactive controls.

On the other dashboards, the center instrument shows the horizon behind fixed wings as the aircraft
banks and pitches. The heading strip above it wraps at north. The two main
readouts show speed in knots and altitude above sea level in feet. The small
arrow inside the altitude dial moves above center on climbs and below it on
descents. The blue toggle rises at night; the amber toggle rises at 80%
throttle. Both are status indicators rather than clickable controls.

**ARM** indicates armed weapons. **LOW** lights below 65 meters of terrain
or water clearance. **SINK** warns when descending faster than 20 m/s
with less than three seconds of clearance at the current descent rate.

## Artwork

Both F-16 variants use three self-contained GLBs aligned to the pilot's eye.
`models/interior/viper_finish.py` bakes the paint, edge wear, fabric and
harness textures into those meshes during export. The panel and consoles
use different projections so raised controls cast contact shadows on their
own surfaces. Keep the GLB import settings with the models: Godot reads
the embedded maps directly. No external texture pack is required.

`viper.gd` mounts the radar and map from the shared instrument atlas and
`viper_faces.gd` draws the other live faces. To rebuild the meshes from
the project root, run the following, then reimport in Godot:

```sh
for part in front sides seat; do
  blender -b --factory-startup --offline-mode --python-exit-code 1 -P "models/interior/viper_$part.py"
done
godot --headless --import
godot --headless -s tests/viper.gd
```

For rendered checks, set `BAY_CAPTURE` to an existing output directory and run
`godot -s tests/viper.gd` with a graphics device. No scan or Downloads folder is needed.

`interior.gd` mounts the original Blender mesh on the aircraft frame. The camera
can rotate independently. `panel.gd` draws a single offscreen instrument atlas
mapped onto the six physical faces. `dashboard.gd` remounts the four
outboard faces without replacing the atlas. Machined bezels, blue index marks,
stitched leather and recessed vents surround them. As the jet turns, the
canopy bow and rail cast moving shadows across the brushed metal, woven
panels and instrument faces. The curved glass reflects the atlas as the eye
moves. Dry splash marks and dust catch the sun and fade in the rain.

To rebuild the mesh in an isolated offline Blender process, from the project root:

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/interior/build.py
```

The exterior uses the [shared 4K artwork](../../models/README.md).
`flight/airframe/` adds a reflective canopy, a clear coat with streaked
wear, moving control surfaces, position lights, strobes, animated wheels and
a veil of condensation over each wing. Wheels are decorative: their deployed
lower edges sit two game meters below the aircraft origin.

After importing in Godot, run `godot --headless -s tests/cockpit_systems.gd`
for the checklist and live instruments. Run `godot -s tests/cockpit_optics.gd`
with a graphics device to check the reflected image.
