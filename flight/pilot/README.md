# Input and sound

Left stick or joystick axes 0/1 steer. Axis 2 controls yaw. Triggers or
shoulder buttons adjust power. A starts/pauses, B retries, X changes camera,
Y toggles cockpit, Start acts as Esc. The most recently active controller
wins. Center dead zone is 14%. Raw joysticks may require an OS mapping
for buttons or twist. Vibration requires a supported controller.

The engine loop combines integer-period harmonics and filtered noise.
Flyby pitch follows closing speed, and the cockpit attenuates engine and
wind. Runway rumble uses a slower filtered loop. N toggles airport chatter
within 9.2 km of SFO. The four short, deliberately indistinct synthetic
clips are generated locally by radio.py (Python standard library); no
live audio, recorded transmissions or speech services are involved.
Run `godot --headless -s tests/pilot.gd` after import.
