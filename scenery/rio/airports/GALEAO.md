# Rebuild the Galeão ground plan

Rebake [galeao.png](galeao.png) and [galeao.json](galeao.json) whenever
the terminal footprints change. The chart supplies the pavement; the plan
positions aircraft, bridges, stop markings and lights. Both work offline.

## Bake

1. Prepare Python 3, librsvg's `rsvg-convert`, Godot and the updated
   [building bounds](../../../models/rio/galeao_bounds.json).
2. Use a local OSM 0.6 map XML extract for west, south, east, north
   `-43.270,-22.834,-43.212,-22.787`. Include referenced nodes, coastline
   ways and the outer ways of SBGL relation 3896781 and apron relations
   17305669 and 17307233.
3. From the repository root, run:

   ```sh
   work=$(mktemp -d)
   python3 -B scenery/rio/airports/bake_galeao.py /path/to/galeao.xml --airside "$work/airside.png"
   godot --headless --path . --import
   godot --headless --path . -s scenery/rio/airports/bake_road_mask.gd -- "$work/airside.png"
   ```

The temporary airside chart omits parking lots and access roads so the
road mask can preserve terminal traffic. After a survey refresh, inspect
the connections along Avenida Vinte de Janeiro and check for pavement
over water. The perimeter fence excludes the terminal forecourts, so the
bake also includes a corridor along the avenue.

## Check the alignment

The 5,376 × 5,120 m chart has one pixel per metre. Its top left is 1,664 m
west and 3,072 m north of `Geo.project(-43.2496, -22.8166)`. Plan coordinates
are metres east and south of that origin; yaw is in radians. The [runways
and traffic circuit](sites.gd) use their own endpoints. The 10/28 return
lane runs from 73% back to 4% of the runway, 142 m to the south side.

The original survey yields 450 taxi paths including the return lane,
27 aprons, 166 lead-ins, 139 stop signs and 1,278 lights. Check stands
1 and 22: their stop nodes are at opposite ends of the mapped ways.
Small maintenance bays get markings but no airliners. Adjacent stop
alternatives share a sign. Aircraft placement, bridge lengths and lane
widths are visual approximations, not navigation data.

The chart and [derived database](galeao.json) use data © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright), 21 December 2026.
The database is available under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
