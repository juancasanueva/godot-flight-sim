# Rebuild the SFO airside chart

The game uses the checked-in chart and plan offline. To rebuild both, run
these commands from the repository root with Python 3, `rsvg-convert`
(librsvg), ImageMagick 7 and a local OpenStreetMap XML extract:

```sh
python3 -B scenery/airport/sfo/bake.py /path/to/sfo.xml
python3 -B tests/sfo_chart.py
godot --headless --import
```

The check reads the shipped assets without an OSM source. It checks the
28L return, pavement coverage, duplicate line segments, taxi lights and
parked aircraft clearance. The original bake has 239 taxi paths, 18 signed
maintenance bays, 17 parked airliners and 923 green lights.

## Source and credit

Chart and plan data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/).
The 2026-12-21 extract combines three XML responses from
`https://api.openstreetmap.org/api/0.6/map?bbox=` (west, south, east, north):

- `-122.407,37.605,-122.378,37.628`
- `-122.407,37.628,-122.378,37.651`
- `-122.378,37.605,-122.349,37.651`

Merge under one `osm` root, keeping one copy of each (element type, ID)
pair. The compiler does not fetch data. The north maintenance apron follows
the [bundled USGS aerial](../README.md); the four playable runway meshes
retain the project's OurAirports endpoints.

## Alignment

- `airside.png` is one metre per pixel, starting at Bay XZ (6400, 19968).
  The airport fence and shoreline limit the pavement. Holding bars and
  service roads are baked; runtime geometry provides thin guidance lines.
- `airside.json` uses absolute Bay metres, not terminal-relative offsets.
  The six traced concourses keep their existing ramp paint and vehicles.
  The N-series labels are simulated maintenance bay numbers, not passenger
  gates. The return lane follows the simulator's 28L circuit, not an
  operating airport procedure.
