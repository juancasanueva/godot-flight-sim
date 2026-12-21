# New York airports

| Field | Player departure or final | Scheduled traffic | Other strips |
| --- | --- | --- | --- |
| John F. Kennedy (KJFK) | 31L | 13L | 04L, 04R |
| LaGuardia (KLGA) | 31 | 04 | — |
| Newark Liberty (KEWR) | 04L | 04R | 11 |

All nine strips accept manual touchdowns in either direction. The chart and
flight controllers share the order returned by `sites.gd:fields()`. Supply that
array to `Field.use_airports` before setup, `Runway.use_airports` before flight,
and the terrain grading constructor. Use `airport.active_strip_index(point)`
for contact effects; the static `Field.strip_index` remains Bay Area only.

Runway positions, widths and numbers come from the FAA's [26 November 2026
NASR airport data](https://www.faa.gov/air_traffic/flight_info/aeronav/aero_data/NASR_Subscription/2026-11-26/).
The catalog projects physical ends from `APT_RWY_END.csv` with the NYC map
projection and rounds widths from `APT_RWY.csv` to metres. It excludes
helipads. This is arcade scenery, not for navigation: displaced thresholds,
procedures and true surface elevations are not modeled.

JFK uses an offline [surveyed ground plan](JFK.md) and its own
[Blender terminal kit](../../../models/nyc/JFK.md), including the TWA Flight
Center and control tower. The airport grades the pavement and terminal
footprints before the first district loads. The road mask keeps access
traffic out of buildings and off the runways without clearing entire
streets along the apron edges.

LaGuardia and Newark still use approximated ramps and the Oakland kit.
All three fields share the SFO passenger aircraft, jetways and liveries.
During service hours (06:00–23:00), five aircraft per field follow a
ten-minute loop with two-minute spacing. The Oakland cadence would put an arriving
aircraft on top of a departing one at JFK. Field clocks are staggered so the
three airports do not rotate at once.

Run `godot --headless --path . -s tests/nyc_airports.gd` to exercise the
catalog, markings, lights, traffic cycle, takeoffs and assisted landings.
Run `godot --headless --path . -s tests/jfk_clearance.gd` to check the
terminal grade, collision footprints and Van Wyck access road.
Run `godot --headless --path . -s tests/jfk_alignment.gd` for the terminal
loop connections, jet bridge endpoints and flight separation checks.
