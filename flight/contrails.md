# Exhaust contrails

Start **Above the clouds** (4), fly level for 10–20 seconds and turn.
Look back at the previous flight path from the cockpit or use the photo
camera to see a long, spreading white trail. The bridge pass stays clear.
The short-lived wingtip vapour in a hard turn is a separate effect.

The condensation band is compressed to fit the playable ceiling: density
rises from 2,800 to 3,320 m. Each engine emits from its plume rim, with a
short gap before visible ice develops. The trail follows the recorded
position and attitude at roughly 10 samples per second. It settles, drifts
with the background breeze and fades over the 20-second recorder window.
A replay starts without ice from before the recording and rebuilds only
the portion preceding the playhead, including during highlights.

Three high-altitude airliners follow staggered routes above the flight
ceiling. Their longer trails are reconstructed from the flight clock, so
pausing or scrubbing does not move them independently of the aircraft.
They are scenery, not targets or collision objects.

Run `godot --headless --path . -s tests/contrails.gd` with an isolated
`XDG_DATA_HOME` to check geometry, visibility, replay and reset behaviour.
