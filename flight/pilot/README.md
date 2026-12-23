# Input and sound

Left stick or joystick axes 0/1 steer. Axis 2 controls yaw. Triggers or
shoulder buttons adjust power. A starts/pauses, B retries, X changes camera,
Y toggles cockpit, Start acts as Esc. The most recently active controller
wins. Center dead zone is 14%. Raw joysticks may require an OS mapping
for buttons or twist. Vibration requires a supported controller.

**CH Combatstick:** In flight, press **button 2** (formerly restart) or **Z**
to cycle through guns, short-range missiles, long-range missiles, Maverick
and weapons safe. **R** still restarts the route. Hold the trigger
for a gun burst, or pull once per missile when **SHOOT** appears. The trigger
does nothing with weapons safe. Hold the small hat to look around in cockpit
or chase view. The chase view recenters on release; the cockpit view stays until
you press **J** or **button 7**. In photo mode it works like right drag.
In the cockpit, **button 7** does what **J** does: it leans in to read the panel, and back.
**Button 6** pauses and resumes, as **Esc** does.
In the flight map, the hat selects a route and the trigger launches it.

**F2 → Flight controls** applies to both the keys and the physical stick.
In **Rate-based**, push sideways for a roll or pull back for a loop.
Deflect farther to rotate faster. Centering stops rotation without leveling
the wings or nose. Choose **Auto-level** to return to level on release.
**Stick sensitivity** scales the axes; a held key overrides only its own axis.

Start from the hangar to hear the selected aircraft's startup sweep.
`voices.gd` synthesizes a different low note, whistle, beating rate and
throttle response for each aircraft and caches the loops locally in memory.

Press **G** for a flyby. The turbine and wind fade faster with distance
than the low exhaust layer, which swells behind the jet. The pitch drops
as it passes. In the cockpit both engine and wind are quieter. The bass
loop is synthesized locally from filtered noise and beating harmonics.
The afterburner also shakes the cockpit view a little, with a kick as it lights.
Runway rumble uses a slower filtered loop. N toggles airport chatter
within 9.2 km of SFO. The four short, deliberately indistinct synthetic
clips are generated locally by radio.py (Python standard library); no
live audio, recorded transmissions or speech services are involved.
Run `godot --headless -s tests/pilot.gd` and
`godot --headless -s tests/showflight.gd` after import.
