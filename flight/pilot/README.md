# Input and sound

Left stick or joystick axes 0/1 steer. Axis 2 controls yaw. Triggers or
shoulder buttons adjust power. A starts/pauses, B retries, X changes camera,
Y toggles cockpit, Start acts as Esc. The most recently active controller
wins. Center dead zone is 14%. Raw joysticks may require an OS mapping
for buttons or twist. Vibration requires a supported controller.

Start from the hangar to hear the selected aircraft's startup sweep.
`voices.gd` synthesizes a different low note, whistle, beating rate and
throttle response for each aircraft and caches the loops locally in memory.

Press **G** for a flyby. The turbine and wind fade faster with distance
than the low exhaust layer, which swells behind the jet. The pitch drops
as it passes. In the cockpit both engine and wind are quieter. The bass
loop is synthesized locally from filtered noise and beating harmonics.
Runway rumble uses a slower filtered loop. N toggles airport chatter
within 9.2 km of SFO. The four short, deliberately indistinct synthetic
clips are generated locally by radio.py (Python standard library); no
live audio, recorded transmissions or speech services are involved.
Run `godot --headless -s tests/pilot.gd` and
`godot --headless -s tests/showflight.gd` after import.
