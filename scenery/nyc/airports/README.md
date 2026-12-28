# New York airports

| Field | Player departure or final | Scheduled traffic | Other strips |
| --- | --- | --- | --- |
| John F. Kennedy (KJFK) | 31L | 13L | 04L, 04R |
| LaGuardia (KLGA) | 31 | 04 | — |
| Newark Liberty (KEWR) | 04L | 04R | 11 |
| Floyd Bennett Field (KNOP) | 01 | 06, F-15EX | — |
| Teterboro (KTEB) | 06 | 01, light aircraft | — |

All 13 strips accept manual touchdowns in either direction. The chart and
flight controllers share the order returned by `sites.gd:fields()`. Supply that
array to `Field.use_airports` before setup, `Runway.use_airports` before flight,
and the terrain grading constructor. Use `airport.active_strip_index(point)`
for contact effects; the static `Field.strip_index` remains Bay Area only.

Runway positions, widths and numbers come from the FAA's [26 November 2026
NASR airport data](https://www.faa.gov/air_traffic/flight_info/aeronav/aero_data/NASR_Subscription/2026-11-26/).
The catalog projects physical ends from `APT_RWY_END.csv` with the NYC map
projection and rounds widths from `APT_RWY.csv` to metres. It excludes
helipads. Teterboro's ends, widths and numbers are the same FAA record as
published by [AirNav](https://www.airnav.com/airport/KTEB) (accessed
2026-12-28). This is arcade scenery, not for navigation: displaced thresholds,
procedures and true surface elevations are not modeled.

## Floyd Bennett Field

New York's first municipal airport was Naval Air Station New York from 1941
and has long been closed to flying. The game uses it as a military field
again, like NAS Alameda in the Bay. NOP was its identifier as an air station.

There is no FAA record of its runways. The two longest ones follow the
pavement that can still be seen in the USGS photograph, measured on the
zoom 16 tiles of
[USGSImageryOnly](https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer)
(1.8 m per pixel, x 19313–19320, y 24663–24671):

| Runway | Ends (longitude, latitude) | Measured | Documented | True bearing |
| --- | --- | --- | --- | --- |
| 01/19 | -73.891060, 40.584357 to -73.889794, 40.603543 | 7,007 ft | 7,000 × 300 ft | 2.9° |
| 06/24 | -73.900437, 40.593808 to -73.883936, 40.604464 | 6,000 ft | 6,000 × 300 ft | 49.6° |

Lengths, widths and numbers of the navy's years come from the
[runway history](https://en.wikipedia.org/wiki/Floyd_Bennett_Field#Runways)
(accessed 2026-12-28). The southern 580 m of 01/19 are weathered concrete
today. The numbers fit the bearings with a magnetic declination of 12° west,
the difference between the true and magnetic headings AirNav lists for
Teterboro. The ramp covers the western half of the old one on Jamaica Bay.
Parallel taxiways and buildings are illustrative.

## Fields added after the survey

The district packs were compiled around the first three fields. For the
others [clearing.gd](clearing.gd) makes room while the city loads, in the
city's own copy of the survey; the packs are not changed. It uses the same
zones as the grading: 35 m around strips, taxiways and ramps.

- Buildings that touch a zone go, along with their collision.
- Streets are cut at the edge. Pieces left between two runways go too.
- Woods and street trees go, also for 250 m beyond each end of a runway.
- The mapped shoreline stays, and its bank is raised to the new ground.

Append new fields to `sites.gd`. If the survey is compiled again, it leaves
room for all of them and there is little left to clear.

## Ramps and traffic

JFK uses an offline [surveyed ground plan](JFK.md) and its own
[Blender terminal kit](../../../models/nyc/JFK.md), including the TWA Flight
Center and control tower. The airport grades the pavement and terminal
footprints before the first district loads. The road mask keeps access
traffic out of buildings and off the runways without clearing entire
streets along the apron edges.

LaGuardia and Newark still use approximated ramps and the Oakland kit.
These and JFK share the SFO passenger aircraft, jetways and liveries.
Teterboro uses the kit of the small fields in the Bay, Floyd Bennett the one
of Alameda: `"naval"` in the catalog selects it and `"rows"` sets where its
two lines of fighters stand.
During service hours (06:00–23:00), five aircraft per airline field follow a
ten-minute loop with two-minute spacing. The Oakland cadence would put an arriving
aircraft on top of a departing one at JFK. Four fighters and two light
aircraft share the same loop at the other fields. Field clocks are staggered
so the airports do not rotate at once.

Run `godot --headless --path . -s tests/nyc_airports.gd` to exercise the
catalog, markings, lights, traffic cycle, takeoffs and assisted landings.
Run `godot --headless --path . -s tests/newyork_fields.gd` to check that
Floyd Bennett and Teterboro are level, dry and clear, and that nothing else
in the city has changed.
Run `godot --headless --path . -s tests/jfk_clearance.gd` to check the
terminal grade, collision footprints and Van Wyck access road.
Run `godot --headless --path . -s tests/jfk_alignment.gd` for the terminal
loop connections, jet bridge endpoints and flight separation checks.
