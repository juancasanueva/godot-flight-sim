# Inspect the airflow effects

In an exterior view, raise the throttle and bank at speed. Look across the
wing for condensation curling over the leading edge. Level out: the wing
mist should lift immediately, but the two trails should widen, drift and
fade over four seconds. Enter photo mode during a turn to freeze the flow.

- **Exhaust:** `plume.gdshader` integrates light through a small box behind the
  jet. Its child refracts the background using the weather noise field.
  The flame and nearby reflected light pulse together. Hiding the plume
  also disables the shimmer and the light for hangar inspection.
- **Wing mist:** `airflow.gd` builds nested profiles in airframe coordinates.
  If the wing shape changes, match the sweep and chord to `models/build.py`.
  The shader follows the same flex angle as the moving wing. Damp air
  lowers the speed and bank needed for mist and trails. Humidity here is
  estimated from the selected weather and precipitation at the aircraft.
- **Trails:** `flight/vapor.gd` samples both tips from a shared pose history.
  Each sample stores the cumulative wind at emission, so only subsequent
  air movement affects its position. Replay restores the sampled ribbon on seeks.
- **Control surfaces:** banking moves the wing tabs and the trailing edge
  of the upright fin; pitch moves the two tail planes. The fin shares the
  body mesh. `surfaces.gdshaderinc` bends both the paint and the trim using
  the fin profile in `models/build.py`. These poses never steer the jet.

Run `godot --headless -s tests/aircraft_live.gd` and
`godot --headless -s tests/airflow.gd` after asset import. Repeat without
`--headless` to check shader compilation on the graphics device.
