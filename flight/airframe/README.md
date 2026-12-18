# Inspect the airflow effects

In an exterior view, raise the throttle and bank at speed. Look across the
wing for condensation curling over the leading edge. Level out: the wing
mist should lift immediately, but the two trails should widen, drift and
fade over four seconds. Enter photo mode during a turn to freeze the flow.

- **Exhaust:** `plume.gdshader` integrates light through a small box behind the
  jet. Its child refracts the background using the weather noise field.
  The flame and nearby reflected light pulse together. Hiding the plume
  also disables the shimmer and the light for hangar inspection. The
  **A-10** has two fixed turbofan outlets: look for heat shimmer behind
  the nacelles at full power, without flame or reflected orange light.
- **Wing mist:** `airflow.gd` builds nested profiles in airframe coordinates.
  If the wing shape changes, match the sweep and chord to `models/build.py`.
  The shader follows the same flex angle as the moving wing. Damp air
  lowers the speed and bank needed for mist and trails. Humidity here is
  estimated from the selected weather and precipitation at the aircraft.
- **Trails:** `flight/vapor.gd` samples both tips from a shared pose history.
  Each sample stores the cumulative wind at emission, so only subsequent
  air movement affects its position. Replay restores the sampled ribbon on seeks.
- **Control surfaces:** bank to see the outboard ailerons on the MiG-29
  and both F-15s move in opposite directions. On the **A-10**, look for
  opposing ailerons, two flap sections per wing and paired rudders. Pitch
  moves the elevators without rotating the fixed tailplane.
  The **F-4E** raises a spoiler above the descending wing. Its original
  model is banked, so the port spoiler and starboard aileron have nonzero
  neutral angles. Both stabilators pivot along their downward slope.
  The local F-16 and Su-35 use flaperons
  that also droop for landing. The F-14 raises spoilers on the descending
  wing and stows them as sweep increases. **Q** and **E** turn the rudder
  independently. Pitch moves both stabilators. These poses never steer the jet.

`wing_panels.gd` separates the painted faces on these aircraft at load
time and rotates them about measured hinge lines. On the Barak II, the
stabilators move together for pitch and in opposite directions for roll.
Each stabilator carries its internal spar from the separate detail mesh.
The rudder pivots about the sloped hinge while the fin and its cap stay fixed.
The F-14 panels ride on
the sweep rig. The F/A-18F and Su-15TM animate their continuous wing skins
in the shader. On the Su-15TM, the outboard ailerons hinge farther aft
than the landing flaps. The bundled F-16 keeps its separate wing tabs.

On the **F-14**, accelerate from cruise toward full thrust. Both wings sweep
back between 170 and 310 m/s. Slow down to extend them. The wingtip lights,
mist and trails follow the moving panels; the glove pylons stay fixed.
On all jets, slow down and lower the gear to see the landing flaps extend.
On afterburning jets the nozzle contracts under dry power and opens again in reheat.
On the **F-22**, the upper and lower jaws move while the sidewalls stay
fixed. The two exhaust plumes follow the height of the openings.
On the **YF-23**, the two flat plumes start inside the recessed exhausts.
The troughs below them stay fixed as the upper lips move.

## Inspect the speed brakes

At speed, pull the throttle back in an exterior view. Look for split doors
beside the F-16 exhaust, a dorsal panel behind either F-15 cockpit, or one
upper and two lower doors between the F-14 engines. The MiG-29 opens one
upper and one lower door between its engines. The Su-15TM opens two pairs
on the rear fuselage. The A-10 opens split panels on the outer wings.
The F-4E lowers the original painted panels beneath the inner wings.
The F/A-18F, Su-35 and F-22 use opposing rudder deflections instead.
On the **Su-57** and **YF-23**, the two tilted fins turn together for yaw
and spread apart for braking. The YF-23 also uses both fins for pitch.
Advance the throttle to retract
the brakes. The animation does not change drag.

`airbrakes.gd` hides the doors when closed so the original textures stay
visible. Its hinges use the fitted body coordinates, including separate
positions for the bundled and local F-16. Run
`godot --headless -s tests/airbrakes.gd` to check the doors and actuators.

## Check the exterior in flight

Run `godot --headless -s tests/aircraft_live.gd` and
`godot --headless -s tests/airflow.gd` after asset import. Repeat without
`--headless` to check shader compilation on the graphics device.

With the [local F-22](../../models/README.md#local-f-22-raptor) installed,
run `BAY_REQUIRE_RAPTOR=1 godot --headless -s tests/raptor.gd` to check
selection, canopy movement, engine startup, flight and the digital cockpit.

With the [local Su-57](../../models/README.md#local-su-57-felon) installed,
run `BAY_REQUIRE_FELON=1 godot --headless -s tests/felon.gd` for the
hangar-to-flight check. In the hangar, press **2** then **O** to see
the rear canopy and its frame lift while the windscreen stays fixed.

With the [local F-35](../../models/README.md#local-f-35-lightning-ii) installed:

- Run `BAY_REQUIRE_LIGHTNING=1 godot --headless -s tests/lightning_model.gd`
  to check the twin nose-wheel assembly’s width and axle alignment.
- Run `BAY_REQUIRE_LIGHTNING=1 godot --headless -s tests/lightning.gd`
  to check tire contact with the hangar floor, the forward-opening canopy,
  single-engine startup and the digital cockpit in flight.

With the [local YF-23](../../models/README.md#local-yf-23-black-widow-ii) installed,
run `BAY_REQUIRE_WIDOW=1 godot --headless -s tests/widow.gd` to check the
rear canopy, engine startup, twin plumes and digital cockpit. Run
`godot --headless -s tests/wing_panels.gd` to check the V-tail and wing hinges.

With the [local F-4E](../../models/README.md#local-kurnass) installed, run
`BAY_REQUIRE_KURNASS=1 godot --headless -s tests/kurnass.gd` to check
the donor landing gear, separate canopy hinges, both crew, twin exhausts
and analog cockpit. In the hangar, press **2** then **O** to lift both
canopies behind the fixed windscreen.

With the [local A-10](../../models/README.md) installed, run
`BAY_REQUIRE_WARTHOG=1 godot --headless -s tests/warthog.gd` for the
hangar-to-flight check. Install the US pack to include the three store pairs.
