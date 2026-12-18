# Flight activities

**7** keeps the current weather for the SFO arrival. **0** launches a second
challenge in rain near sunset. Touchdown awards up to 100 points for a level,
gentle arrival near the center and marked zone. The S-key assist caps the
score at 85. Press **R** to retry. Crashing does not earn a score.

**O** starts a timed sightseeing run. Press again to switch between the Strait
and Peninsula routes. Fly through each amber gate in order. The blue dots preview
the following gate. The HUD gives bearing, distance and elapsed time. The
checkpoint volume is a sphere centered on the ring. H hides the guides.

Each successful touchdown on these approaches or completed tour creates a new
small JSON result in `user://bay-logbook/`. Scores, best times, completed flights,
distance and top speed are rebuilt from those files; unfinished flights and
replays do not count. No account or network is needed.

## Flight map

**M** or gamepad Back suspends aircraft motion. Select a numbered pin or
departure with the mouse, arrow keys or D-pad. Double-click a departure,
click Fly or press Enter, Space or A to launch. M or Esc returns without
changing the flight. Click open terrain or water in the undimmed area to
place a custom start 420 m above the local surface. Use the wheel or left
and right arrows to change the heading in 5° steps.

The map uses the bundled aerial imagery and relief, north up. Marker leader
lines end at the actual starts. The chart and score readouts are tested by
`godot --headless -s tests/chart.gd` and `godot --headless -s tests/activity.gd`.

## Offshore range

Select **15** on the map for a low pass over three floating boards, two
decommissioned vehicles on pontoons, two crossing vessels and two drones.
Press **Z** to arm the guns and show the sight. Hold **Space** or **left mouse**
to fire. Press **Z** again to disarm. Amber ticks flash around the green sight on contact. It can
take several hits to destroy a target. A wreck counts once, even if you
shoot it again. The tally lasts for the sortie, not the logbook.

Press **T** to cycle targets from nearest to farthest. Only the locked target
has a green box. It shows distance (**RNG**), direction from your aircraft (**BRG**) and,
for ships and drones, direction of travel (**HDG**). If it leaves the screen
or is destroyed, the nearest visible target is selected again. Rebind
**Cycle range target** in **F2 → Keyboard**. **U** changes lighting even while armed.

Press **R** to try another pass. Changing aircraft also resets the range.
Rewinding a replay restores the appearance of the targets at that instant
without changing your live tally or ammunition.

Run `godot --headless -s tests/gunnery.gd` for the map-to-replay check.
The focused checks are `tests/gun_*.gd`.
