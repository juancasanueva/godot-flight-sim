# Forest fires

In clear weather, fly northwest from the Golden Gate midpoint on heading
317° for about 9.5 km to reach the Marin fire. Look for an ash column rising
above the hills. At night, the glow is easiest to see on a low pass.

The three fictional burn sites lie in dense patches of the bundled canopy.
World coordinates in meters (east, south) from the Golden Gate midpoint:

| Site | X | Z |
| --- | ---: | ---: |
| Marin | −6,450 | −7,000 |
| San Bruno | 3,650 | 15,825 |
| East Bay | 25,850 | 775 |

Flames and smoke start on the sampled terrain and thin in local rain.
The wind follows the westbound lower cloud deck. These are scenic effects:
no obstacles, damage, spreading or changes to the terrain.

Each quality preset keeps both layers. Performance reduces puff and flame
counts and omits the light cast on nearby trees. Animation uses the recorded
Bay Life clock so a replay seek reconstructs the column without a particle
history. Check placement, weather and replay with
`godot --headless --path . -s tests/wildfires.gd`.
