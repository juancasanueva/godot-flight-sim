# The campaign

TOTAL WAR is one war for a city, from 21 June at 05:40 until one side has won. It
never waits for a mission: it goes on while you read the map and while you fly.
There is a war for San Francisco Bay and one for New York, each with its own save.
Whichever city you fly in is the one that **F3** opens.

| | San Francisco Bay | New York |
| --- | --- | --- |
| The invasion holds | The peninsula, Marin and Richmond | Most of Queens and Brooklyn, and a bridgehead on Staten Island |
| The front | Hills and towns south of San Francisco | The East River and its bridges, and the Narrows |
| Your home | NAS Alameda | Newark Liberty |
| Airfields to take | San Francisco, Half Moon Bay, San Carlos | Kennedy, LaGuardia, Floyd Bennett Field |
| Carrier | Yes | No |

## Rules of the war

- **Places.** Thirty towns in the Bay and 39 in New York: airfields, ports,
  depots, power stations, radar sites and headquarters, joined by the real
  roads. The front runs between them.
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
  its difficulty, which counts for both cities. Lose the field of your squadron and it is lost.

Weapons keep their real names but not their real reach: the maps are about 50 km
across, so distances and speeds of missiles are scaled to them.

## How it is built

| File | What it does |
| --- | --- |
| `war.gd` | The whole state, the clock and repairs. Steps of 15 seconds, one seed, no nodes. |
| `land.gd`, `staff.gd`, `skies.gd`, `intel.gd` | Ground war, tasking, flights and what our side knows. Functions only. |
| `theatre.gd`, `roster.gd`, `pieces.gd` | The board, units and weapons, the records. |
| `theatres/` | What each city brings: places and roads, forces of the first morning, map pictures and words. `plan.gd` explains every field. |
| `front.gd` | The front line, from who holds what. |
| `grounds.gd`, `theatres/*.dat` | Where things stand: open, dry and level spots without trees or roads. In New York also how high the roofs are, for low flights. |
| `survey/` | Finds all that in the scenery of a city. |
| `archive.gd` | The save, one per city: `user://campaign.war` is the Bay, `user://campaign-york.war` New York. |
| `screen/` | Map, tasking order, planning, briefing, debriefing, and `aloft.gd`, the map for the pilot in the air. |
| `sortie/` | What of the war is near the player: vehicles, batteries, jets, fires, the task and the report. |
| `command.gd` | Connects screen, sortie and war with the game. |

Around the player the tables hand their flights and units over to `sortie/`, where they
stand, drive, fly and shoot, and take them back afterwards. Everything there is a
function of the sortie clock, so **L** replays it like any other flight.

Survey the ground again after changes to the scenery or the places, for `bay` or `york`:

```sh
godot --headless --path . -s flight/campaign/survey/survey.gd -- york
```

The map pictures come from `screen/relief/bake.py`, which explains itself. New York
needs `screen/relief/ground.gd` first, for its water and streets.

Tests: `campaign_theatres` holds every city to what the war expects of it,
`campaign_saves` keeps their wars apart, and `campaign_words` reads the pages of New York.
`campaign_land`, `campaign_air`, `campaign_screen`, `campaign_sortie` and
`campaign_tasks` play the Bay, `newyork_sortie` flies over New York. Run them with
`python3 tests/run.py`. The models are described in
[models/README.md](../../models/README.md#campaign).

## Another city

1. Write `theatres/<city>.gd` after the model of `theatres/york.gd`, and add it to
   `CITIES` in `theatre.gd`.
2. Add the city to `CITIES` in `survey/survey.gd` and run it.
3. Add its area to `screen/relief/bake.py` and bake `near`, `wide` and `streets`.
4. Name the city in `_theatre()` of `flight/missions/director.gd`, so that the board
   of missions offers the war.
5. Give its towers their lines in [the radio](../radio/README.md).
6. Run `campaign_theatres`, and let a few wars run without a player: both sides
   should have a chance.

## Credits

The map uses [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) with
USGS heights and streets by [OpenStreetMap](https://www.openstreetmap.org/copyright)
contributors. Its typefaces are [Barlow Condensed](https://github.com/jpt/barlow) and
[IBM Plex Mono](https://github.com/IBM/plex), both under the SIL Open Font License 1.1,
included in `screen/fonts/`.
