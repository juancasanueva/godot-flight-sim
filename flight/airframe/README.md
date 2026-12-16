# Inspect the airflow effects

In an exterior view, raise the throttle and bank at speed. Look across the
wing for condensation curling over the leading edge. Level out: the wing
mist should lift immediately, but the two trails should widen, drift and
fade over four seconds. Enter photo mode during a turn to freeze the flow.

- **Exhaust:** `plume.gdshader` integrates light through a small box behind the
  jet. Its child refracts the background using the weather noise field.
  Hiding the plume also disables the shimmer for hangar inspection.
- **Wing mist:** `airflow.gd` builds nested profiles in airframe coordinates.
  If the wing shape changes, match the sweep and chord to `models/build.py`.
  The shader follows the same flex angle as the moving wing.
- **Trails:** `flight/vapor.gd` samples both tips from a shared pose history.
  Each sample stores the cumulative wind at emission, so only subsequent
  air movement affects its position. Clear the history on replay seeks.

Run `godot --headless -s tests/airflow.gd` after asset import. Repeat without
`--headless` to check shader compilation on the graphics device.
