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

Press **Tab** to switch between Routes and Airports. All five airports
offer a departure and approach. KSFO uses the same starts as **6** and
**7** on Routes, including the original approach scoring.

The map uses the bundled aerial imagery and relief, north up. The cyan
fighter on either page points along your current heading. Marker leader
lines end at the actual starts. The chart and score readouts are tested by
`godot --headless -s tests/chart.gd` and `godot --headless -s tests/activity.gd`.

## SF Bay range

Select **15** on the map for a northbound pass over San Francisco Bay,
clear of the carrier approach. Stay low for three floating boards, two tanks
on pontoons and two crossing T-22 ships. For air-to-air practice, climb toward
**15 Banshee drones**. Five patrol **4.3–8.1 km** downrange at about
**850–1,500 m**. Ten more patrol **9.5–18.5 km** downrange at about
**1,150–2,450 m**, mostly west of the centerline. The
[bundled range models](../../models/README.md#bundled-range-models) also
include a T-62 and a T-72 on the pontoons.

The range controls appear for the first four seconds of each pass.
Press **Z** to cycle guns → short-range missiles → long-range missiles → Maverick → safe.
Hold **Space** or **left mouse** for gunfire. Amber ticks flash on contact. It can
take several hits to destroy a target. A wreck counts once, even if you
shoot it again. The tally lasts for the sortie, not the logbook.

Short-range (3 km) and long-range (9 km) missiles select drones only. The HUD
names them by jet: AIM-9X and AIM-120 on the F-16, R-73 and R-77 on the Su-35.
The **AGM-65 Maverick** (6 km) selects tanks and ships only. Practice
boards fade if they block the Maverick sight’s view of the selected target.

Bring the target inside the circle and within range. A green diamond inside
the square and **SHOOT** above it appear together. Press **Space** or **left mouse**
once to launch. Both cues disappear while the missile tracks its target.
You can select another target with **T**. Only one missile can be in flight per target.

Press **T** to cycle targets from nearest to farthest. Only the locked target
has a green square. Its size stays constant as you close in. The label shows
distance (**RNG**), direction from your aircraft (**BRG**) and,
for ships and drones, direction of travel (**HDG**). If it leaves the screen
or is destroyed, the nearest visible target is selected again. Rebind
**Cycle range target** in **F2 → Keyboard**. **U** changes lighting even while armed.

Press **R** to try another pass. Changing aircraft also resets the range.
Rewinding a replay restores the appearance of the targets at that instant
without changing your live tally or ammunition.

Run `godot --headless -s tests/gunnery.gd` for the map-to-replay check.
Run `godot --headless -s tests/missiles.gd` for missile tracking and replay.
The focused gun checks are `tests/gun_*.gd`.
