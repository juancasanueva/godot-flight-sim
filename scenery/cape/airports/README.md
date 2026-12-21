# Cape Town airfields

| Field | Player start / final | Scheduled traffic |
| --- | --- | --- |
| Cape Town International (FACT) | 01 | 16 · five passenger jets |
| Ysterplaat (FAYP) | 02 | 02 · two trainers |

Land manually in either direction on all three strips. The shared airport
runtime provides wet pavement, touchdown wear, runway signs and lights,
gate services and a 10-minute circuit between 06:00 and 23:00. This is
arcade scenery, not a navigation chart: both fields use the simulator's
4 m datum. The regional overflight is raised 230 m above the usual
route to clear Table Mountain. Ysterplaat reuses the regional hangar and training fleet layout.

FACT uses a surveyed chart, 16 parked airliners, nine passenger bridges
and 503 taxi lights. The central vaulted hall, concourses, control tower,
parkades and maintenance campus are stylized. The 16/34 circuit adds
a parallel return lane to the mapped taxiways. Its 128 m offset, the
4% re-entry and 73% exit must match the runtime circuit.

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

Runway endpoints, widths and numbers: [OurAirports](https://ourairports.com/data/),
public domain. Ground plan, chart and building layout: © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright), 21 December 2026.
The [derived plan](fact.json) and [footprints](fact_bounds.json) are
available under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
