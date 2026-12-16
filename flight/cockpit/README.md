# Cockpit view

Press **I** in flight to enter the cockpit. Look around to see the side panels
and lower console. **H** hides the entire interior, including the canopy.

The center instrument shows the horizon behind fixed wings as the aircraft
banks and pitches. The heading strip above it wraps at north. The two round
dials show speed in knots and altitude above sea level in feet.

The left display shows throttle, not speed: the setting changes before the
aircraft catches up. The right display shows clearance above terrain or water.
It turns amber below 65 meters of clearance, even at high altitude over hills.
Night lighting changes the instrument colors without changing the readings.

## Artwork

`interior.gd` mounts the original Blender mesh on the aircraft frame. The camera
can rotate independently. `panel.gd` draws a single offscreen instrument atlas
mapped onto the six physical faces. The glass uses a faint distorted reflection
of that atlas and procedural scuff highlights concentrated near the sun.

To rebuild the mesh in an isolated offline Blender process, from the project root:

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/interior/build.py
```

The exterior keeps the embedded Pacific Haze artwork. `flight/airframe/` adds
a clear coat with streaked wear, position lights, strobes, animated wheels and
a veil of condensation over each wing. Wheels are decorative: their deployed
lower edges sit two game meters below the aircraft origin.

After importing in Godot, run `godot --headless -s tests/cockpit.gd` and
`godot --headless -s tests/airframe.gd` to check both views.
