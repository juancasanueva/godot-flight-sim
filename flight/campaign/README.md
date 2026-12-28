# The campaign

TOTAL WAR is one war for San Francisco Bay, from 21 June at 05:40 until one side
has won. It never waits for a mission: it goes on while you read the map and
while you fly.

## Rules of the war

- **Places.** Thirty towns, airfields, ports, depots, power stations, radar sites
  and headquarters, joined by the real roads. The front runs between them.
- **Ground.** Tank, rifle and artillery battalions drive those roads, dig in and
  fight. A place changes hands once its defenders are gone and an attacker has
  stood there for twenty minutes.
- **Airfields.** Squadrons fly from the fields that their side holds, and leave a
  field that is about to fall. Three hits on its runways close a field, and every
  further one keeps it closed for longer. Engineers fill all the holes in about four hours.
- **Air defence.** Every battery has its own reach and a floor below which it sees
  nothing. Without its radar it is blind until a new one arrives. Radar sites and
  radar planes warn the fighters: destroy them and the other side reacts late.
- **Supply.** Depots, ports and power stations decide how fast battalions fill up,
  aircraft arrive and damage is repaired.
- **Intelligence.** The map shows enemy units where somebody last saw them. News
  fade after three hours and are gone after eight. Buildings look as they did on
  the last pictures. Reconnaissance brings new ones.
- **The end.** Hold every airfield of the invasion and the war is won, with the medal of
  its difficulty. Lose NAS Alameda and it is lost.

Weapons keep their real names but not their real reach: the map is 36 by 51 km,
so distances and speeds of missiles are scaled to it.

## How it is built

| File | What it does |
| --- | --- |
| `war.gd` | The whole state, the clock and repairs. Steps of 15 seconds, one seed, no nodes. |
| `land.gd`, `staff.gd`, `skies.gd`, `intel.gd` | Ground war, tasking, flights and what our side knows. Functions only. |
| `theatre.gd`, `roster.gd`, `pieces.gd` | The board, units and weapons, the records. |
| `theatres/` | What each city brings: places and roads, forces of the first morning, map pictures and words. `plan.gd` explains every field. |
| `front.gd` | The front line, from who holds what. |
| `grounds.gd`, `theatres/*.dat` | Where things stand: open, dry and level spots without trees or roads. |
| `archive.gd` | The save, one per city: `user://campaign.war` is the Bay. |
| `screen/` | Map, tasking order, planning, briefing, debriefing, and `aloft.gd`, the map for the pilot in the air. |
| `sortie/` | What of the war is near the player: vehicles, batteries, jets, fires, the task and the report. |
| `command.gd` | Connects screen, sortie and war with the game. |

Around the player the tables hand their flights and units over to `sortie/`, where they
stand, drive, fly and shoot, and take them back afterwards. Everything there is a
function of the sortie clock, so **L** replays it like any other flight.

Survey the ground again after changes to the scenery or the places:

```sh
godot --headless --path . -s flight/campaign/survey.gd
```

Tests: `campaign_land`, `campaign_air`, `campaign_screen`, `campaign_sortie` and
`campaign_tasks`, run with `python3 tests/run.py`. The models are described in
[models/README.md](../../models/README.md#campaign).

## Credits

The map uses [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) with
USGS heights and streets by [OpenStreetMap](https://www.openstreetmap.org/copyright)
contributors. Its typefaces are [Barlow Condensed](https://github.com/jpt/barlow) and
[IBM Plex Mono](https://github.com/IBM/plex), both under the SIL Open Font License 1.1,
included in `screen/fonts/`.
