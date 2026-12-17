# Cockpit view

Press **I** in flight to enter the cockpit. Look around to see the side panels
and lower console. **H** hides the entire interior, including the canopy.

Switch aircraft in the hangar to change the 3D dashboard. The Falcon keeps
three exposed round instruments. The Hornet puts the throttle and clearance
screens in raised pods, the Eagle II uses digital tapes across a glass strip,
and the Strike Eagle has stepped shades and brass-rimmed instruments.
The Tomcat uses a sea-gray panel with large ivory-rimmed dials.
The Su-35 pairs four digital displays with a teal instrument panel.
These are stylized game interiors, not replicas.

The center instrument shows the horizon behind fixed wings as the aircraft
banks and pitches. The heading strip above it wraps at north. The two main
readouts show speed in knots and altitude above sea level in feet. The small
arrow inside the altitude dial moves above center on climbs and below it on
descents. The blue toggle rises at night; the amber toggle rises at 80%
throttle. Both are status indicators rather than clickable controls.

The left auxiliary display shows throttle, not speed: the setting changes before the
aircraft catches up. The right auxiliary display shows clearance above terrain or water.
It turns amber below 65 meters of clearance, even at high altitude over hills.
Night lighting changes the instrument colors without changing the readings.

## Artwork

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

After importing in Godot, run `godot --headless -s tests/cockpit.gd` and
`godot --headless -s tests/airframe.gd` to check both views.
