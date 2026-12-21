# Rebuild the JFK ground plan

The simulator reads [jfk.png](jfk.png) for pavement and [jfk.json](jfk.json)
for taxi guidance, stop markings, lights and parked aircraft. Rebuild both
after moving buildings: bridge lengths depend on the terminal footprints.
No network connection or Python installation is needed to fly.

## Bake

1. Rebuild the [terminal bounds](../../../models/nyc/jfk_bounds.json) if the
   models changed. Install Python 3 and librsvg's `rsvg-convert`.
2. Put these local OSM 0.6 map XML extracts in one directory. Include all
   referenced nodes and the outer way of the Terminal 8 apron relation.

   | File | West, south, east, north (degrees) |
   | --- | --- |
   | west.xml | -73.823, 40.620, -73.797, 40.653 |
   | center.xml | -73.797, 40.620, -73.772, 40.652 |
   | east.xml | -73.772, 40.620, -73.750, 40.652 |
   | north.xml | -73.807, 40.652, -73.765, 40.661 |

3. From the repository root, run:

   ```sh
   work=$(mktemp -d)
   python3 -B scenery/nyc/airports/bake_jfk.py /path/to/extracts --airside "$work/airside.png"
   godot --headless --path . --import
   godot --headless --path . -s scenery/nyc/airports/bake_road_mask.gd -- "$work/airside.png"
   godot --headless --path . -s tests/jfk_clearance.gd
   ```

   The temporary airside chart omits roads and parking lots. The second bake
   compares both charts to keep traffic lanes alongside aprons. It stores
   the road mask and compact grading strips in `road_mask.res`.

With the original survey, expect 250 taxi paths, 20 apron outlines, 288
lead-ins, 219 stop signs, 152 parked jets, 64 bridges and 1,741 lights.
After a data refresh, inspect stand letters, wing clearance, the ends of
the Van Wyck and JFK expressway ramps, and the Jamaica Bay shoreline.

## Coordinates and assumptions

The chart covers 6,656 × 5,120 metres at one pixel per metre. Its top left
is 3,584 m west and 2,560 m north of `Geo.project(-73.7835, 40.641)`.
Plan coordinates are metres east and south of that origin; yaw is in radians.
The [playable runway catalog](sites.gd) stays separate. The 13L traffic
circuit adds a return lane 170 m from the centreline between 4% and 73%
of the runway length.

The chart shows New Terminal 1 and its approach ramps as built, using the
mapped construction outlines. It omits two service spurs reaching over
water. Pavement widths, stand selection and bridge attachment are visual
approximations, not navigation data.

The chart and [derived database](jfk.json) use data © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright), 21 December 2026.
The database is available under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
