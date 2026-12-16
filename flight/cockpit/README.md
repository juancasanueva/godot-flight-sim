# Cockpit view

Press **I** in flight to switch to the cockpit. The center instrument shows
the horizon moving behind fixed wings as the aircraft banks and pitches.
The heading strip above it wraps at north. The two round dials show speed
in knots and altitude above sea level in feet.

The left display shows throttle, not speed: the setting changes before the
aircraft catches up. The right display shows clearance above terrain or water.
It turns amber below 65 meters of clearance, even at high altitude over hills.
Night lighting changes the instrument colors without changing the readings.

`panel.gd` draws a fictional arcade instrument panel in screen space. It reads
the existing motion model and the game's clearance estimate via `update_flight`;
it never moves the aircraft or consumes input. To check the readings after
import, run `godot --headless -s tests/cockpit.gd` from the project root.
