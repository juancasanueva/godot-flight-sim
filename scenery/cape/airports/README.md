# Cape Town airfields

| Field | Player start / final | Scheduled traffic |
| --- | --- | --- |
| Cape Town International (FACT) | 01 | 16 · five passenger jets |
| Ysterplaat (FAYP) | 02 | 02 · two trainers |
| Wingfield (FAWF) | 02 | 23 · four F-15EXs |
| Youngsfield (FAYF) | 02 | 02 · two trainers |

Land manually in either direction on all six strips. The shared airport
runtime provides wet pavement, touchdown wear, runway signs and lights,
gate services and a 10-minute circuit between 06:00 and 23:00. This is
arcade scenery, not a navigation chart: all fields use the simulator's
4 m datum. The regional overflight is raised 230 m above the usual
route to clear Table Mountain. Ysterplaat and Youngsfield reuse the
regional hangar and training fleet layout, Wingfield the
[naval one](../../airport/README.md) of Alameda.

FACT uses a surveyed chart, 16 parked airliners, nine passenger bridges
and 503 taxi lights. The central vaulted hall, concourses, control tower,
parkades and maintenance campus are stylized. The 16/34 circuit adds
a parallel return lane to the mapped taxiways. Its 128 m offset, the
4% re-entry and 73% exit must match the runtime circuit.

## Wingfield

Royal Naval Air Station Wingfield, HMS Malagas, from 1942 to 1946. It has long
been closed to flying. FAWF is not a real code: it is free in OurAirports,
which lists the field without one.

The Admiralty handbook of August 1945, as published by the
[Royal Navy Research Archive](https://www.royalnavyresearcharchive.org.uk/FAA-Bases/Wingfield.htm),
gives four concrete runways, all 30 yards wide. The game has two of them:

| Runway | Handbook | Ends (longitude, latitude) | Length | True bearing |
| --- | --- | --- | --- | --- |
| 02/20 | QDM 024, 1,420 yd | 18.530645, -33.911600 to 18.530523, -33.899932 | 1,298 m | 359.5° |
| 05/23 | QDM 046, 1,050 yd | 18.529256, -33.912768 to 18.533150, -33.904768 | 960 m | 22° |

02/20 lies on its trace in the satellite picture, about 1,300 m long and good
to about 20 m. 05/23 has the documented length and bearing; its place, in the
open band beside Acacia Park, is ours. The numbers are those of 1945, when the
magnetic declination was about 24° west. 00/18 and 14/32 are left out. The
taxiways, the ramp and its buildings are illustrative.

Traffic lands on 23 and leaves to the south-west. On 05 it would meet the
trainers on their way to Ysterplaat, 3 km to the west.

## Youngsfield

A closed station of the South African Air Force in Ottery, still military
ground. FAYF is not a real code either. **The layout of its runways is not
documented, so the position of this one is illustrative.** It takes the long
axis of the open ground between the M5 and the buildings of the base: 1,002 m
from 18.490254, -34.012068 to 18.488742, -34.003164, true bearing 352°. The
numbers follow today's declination of about 26° west, as at Ysterplaat.

## Fields added after the survey

The survey was compiled around FACT and Ysterplaat (`SURVEYED` in
[sites.gd](sites.gd)). For the others the city makes room while it loads, in
its own copy; the packs are not changed:

- The ground, 13 to 31 m high here, goes down to the 4 m datum. Its shoulders
  rise by about 15 %, 24 % at the steepest, and by 5.2 % beyond the runway
  ends, below the 6 % glide path. `grade_approaches` does this for the bake
  as well.
- Buildings go from the field and from 250 m beyond each runway end: 17 at
  Wingfield and 10 at Youngsfield, all of them outside the fields.
- Streets are cut at the edge of the field: 1.5 km of the old perimeter tracks
  and service roads at Wingfield, none at Youngsfield.
- Woods go from the same places. New York's
  [clearing.gd](../../nyc/airports/clearing.gd) does all three.

The M5, the N7 and the other main roads are whole but follow the lowered
ground. The M5 and Wetton Road dip by up to 23 m at the north end of
Youngsfield, the N7 by up to 9 m.

Append new fields to `sites.gd`. [bake.gd](../terrain/bake.gd) compiles the
survey with the first `SURVEYED` fields only: it drops whole roads that touch
a field, which would take parts of the M5.

Run `godot --headless --path . -s tests/cape_fields.gd` to check that both
fields are level, dry and clear, that their traffic keeps away from the
others, and that nothing else in the city has changed.

## Rebuild FACT

Use a disposable Blender 5.3 factory scene and the local Blender MCP
add-on. Run from the repository root. This replaces the terminal GLB and
14 contact boxes. The shared NYC and Rio primitives supply the frame,
glass galleries, hangars and materials.

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 --python-expr '
from pathlib import Path
import runpy
addon = Path.home() / ".config/blender/5.3/scripts/addons/blender_mcp.py"
server = runpy.run_path(str(addon))["BlenderMCPServer"]()
source = Path("models/nyc/landmarks.py").read_text().split("stone = paint")[0]
source += Path("models/rio/galeao.py").read_text().split("crescent(1,")[0]
print(server.execute_code(source + Path("scenery/cape/airports/terminal.py").read_text())["result"])
'
```

Obtain an OpenStreetMap 0.6 XML extract for west, south, east, north
`18.583,-33.991,18.617,-33.957`. Include all referenced nodes, aerodrome
way 66024072 and the outer ways of Apron A. Use Python 3, librsvg's
`rsvg-convert` and Godot. Rebuild the plan after any building changes:
the boarding bridges are sized against the exported terminal walls.

```sh
work=$(mktemp -d)
python3 -B scenery/cape/airports/bake_fact.py /path/to/fact.osm "$work/airside.png"
godot --headless --path . --import
godot --headless --path . -s scenery/cape/airports/bake_road_mask.gd -- "$work/airside.png"
godot --headless --path . -s tests/cape_airports.gd
```

The chart is 2,304 × 3,584 metres at one pixel per metre. All chart and
building coordinates are metres east and south of
`Geo.project(18.604, -33.974)`, not the centre of the runway grading rectangle. Rebuild the
Cape survey if changing runway footprints or approach zones.

## Sources

Runway endpoints, widths and numbers of FACT and Ysterplaat:
[OurAirports](https://ourairports.com/data/), public domain. Ground plan, chart and building layout: © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright), 21 December 2026.
The [derived plan](fact.json) and [footprints](fact_bounds.json) are
available under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
