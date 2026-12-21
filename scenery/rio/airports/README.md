# Rio airports

| Airport | Player start / final | Scheduled traffic |
| --- | --- | --- |
| Galeão (SBGL) | 15 | 10 · passenger jets |
| Santos Dumont (SBRJ) | 20L | 20R · passenger jets |
| Jacarepaguá (SBJR) | 03 | 03 · trainers |

Manual landings work in either direction on all five strips. The [OurAirports
runway survey](https://ourairports.com/data/) supplies physical ends, widths
and designators. This is arcade scenery: the airfields share a 4 m datum,
with approximate taxiways, terminal layouts and schedules. The simulation
does not model displaced thresholds or real approach procedures.

Galeão has [custom Blender buildings](../../../models/rio/GALEAO.md), including
the curved terminals, Pier Sul, control tower, parking deck and hangars.
Its [offline ground plan](GALEAO.md) includes marked taxiways and aprons,
65 parked aircraft, 30 passenger bridges and night lighting. The road mask
keeps cars off the airside pavement while preserving the terminal approaches.
Run `godot --headless -s tests/galeao_clearance.gd` after rebuilding the plan.

Santos Dumont retains the Oakland layout. Both passenger airports reuse
the SFO fleet. Five jets per field fly the shared ten-minute circuit between
06:00 and 23:00. At
Jacarepaguá two trainers share the player's runway. Changing a taxiway offset
also changes when a flight rejoins the runway, so check separation after edits.

Run `godot --headless --path . -s tests/rio_airports.gd` to check runway
contact, takeoffs and landings, lights and ground services, traffic spacing
and approach grading. Rebuild the Rio terrain pack when changing footprints
or approaches: the offline survey excludes obstacles before saving the cells.
