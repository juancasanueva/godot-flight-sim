# South Bay and San Francisco International

The extension continues the [bay frame](../README.md) for two more rows of
zoom-12 tiles. All three raster assets are offline. Data accessed 2026-12-16.

- [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/), same
  sources and attribution as the northern grid. The southern Terrarium tiles
  at zoom 12, x 653–657 and y 1585–1586, are packed into south.png in the same
  RG height format. The apron and runway strips are leveled to 4 m with
  tapered margins for gameplay. The CPU and GPU read the same height map.
- USDA, USGS The National Map [USGSImageryOnly](https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer).
  Peninsula: 13/1306–1315/3170–3173 (zoom/x/y). SFO inset:
  16/10484–10495/25360–25371. Both use west-to-east, north-to-south XYZ
  mosaics, JPEG quality 92 and mipmaps.
- Four strips use projected endpoint pairs from [OurAirports](https://ourairports.com/airports/KSFO/runways.html)
  ([public domain data](https://ourairports.com/data/)). The [offline
  chart](sfo/README.md) uses OpenStreetMap taxiways, aprons and stand
  lead-ins. Markings, lights, buildings and operations are illustrative.
  Buildings and traffic here are decorative, not collision models.

## SFO terminal and maintenance ramp

The [Blender terminal](SFO_MODEL.md) wraps the garage and AirTrain guideway.
The approach from Bayshore passes under the International Terminal and
joins the curb loop. The tower, departures halls and walkways light up
with the airport. North of the parallel runways, 17 airliners and their
service cars occupy the marked maintenance ramp.

The four playable strips sit above the chart. The six passenger piers
keep their own gate panels, so the mapped pavement sits 2 cm below them.
The 28L exit and taxi return follow the existing animated circuit. After
rebaking the chart, run these checks from the project root:

```sh
godot --headless -s scenery/airport/sfo/grade.gd
godot --headless --import
godot --headless -s tests/sfo.gd
```

The offline grading step raises low, dry samples in `south.png` under the
chart and hangar slabs to 4 m. It never lowers terrain. If shrinking the
footprint, start with the pre-expansion peninsula raster.

## Runway wear across cities

The [asphalt shader](asphalt.gdshader) layers paired tire streaks under the
paint at both ends of each runway. The wear pattern is fixed per approach,
not recorded from live landings. Shorter strips have a more compact touchdown
zone. From a distance, individual tracks blend into a broader rubber stain.
Taxiways and aprons skip this pass.

With a display, run `godot --path . -s tests/runway_wear.gd` to check both
ends of all 40 runways in the Bay Area, New York, Paris and Rio de Janeiro,
and of the three at Wingfield and Youngsfield in Cape Town.

## Rebuild the airport models

The scenery and aircraft are original Blender art. Run the scripts from
the project root in fresh offline sessions. `build.py` writes the terminal,
apron kit and commuter; `airliner.py` writes the runway aircraft and jetway by
default. Pass `-- --airliner` to skip the jetway or `-- --commuter` to
build only the teal transfer jet.

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P scenery/airport/build.py
blender -b --factory-startup --offline-mode --python-exit-code 1 -P scenery/airport/apron/airliner.py
godot --headless --import
godot --headless -s tests/airport.gd
```

The aircraft commands also replace the corresponding editable files in
`models/source/`. `Airliner.blend` previews a blue and gold livery; the
game uses UV finish IDs on one surface for airline colors, lights and
gear retraction. `Commuter.blend` uses six fixed materials and a cabin
origin 3.57 m above the tires. It serves apron transfers, the
coastal flight and the escort mission.

This is a fictional arcade environment, not for navigation.

## Watch the morning rush

Start **6** at **08:00** and look left. On the parallel runway, a jet
accelerates while the next arrival is on final. Each arrival touches down,
brakes, takes the fourth exit, taxis back and lines up for departure.
The player's runway stays clear. There is one arrival and one departure
every minute from 07:00–10:00 and 16:00–20:00, and every two minutes
during the rest of the 06:00–23:00 service day.

The six terminal fingers have 54 parked airliners in seven fictional
liveries. The stands combine `airliner.glb` and `jetway.glb`.
The aircraft and equipment have separate transforms so different fuselage
lengths can share the same bridge position. The runway fleet uses the same
airliner mesh, with lights and retracting wheels.

## Follow a transfer

Set the hour to **08:00** and look northwest from the terminal ring, toward
the control tower. A jet is docked on the tower side while another is
taxiing. The four active bridges have sliding sleeves and wheeled cabs.
Each retracts before pushback and extends only after the receiving jet
stops. The two commuters exchange terminals on separate routes, each
taking four minutes for a round trip. Transfers follow the field's day
service (06:00 to 23:00); a manual hour change seeks the timetable.

Twelve loops carry 24 shuttle buses, 36 checkerboard patrol cars, 24
service trucks and 12 tugs towing three baggage carts each. The lounges behind the tinted
glass contain seating, boarding counters and flight boards. Eight open
hangars include cranes, overhead beams and work bays. These are visual
details, not interactive interiors.

The Blender script also writes `apron/kit.glb`, a library of local meshes.
The four gate indices in `active_gates` correspond to the stand locations
in `apron/operations.gd`; keep them aligned when changing the layout.
After import, run `godot --headless -s tests/apron.gd` for transfers,
then run the same command with `tests/stands.gd`, `tests/ramp_fleet.gd`
and `tests/runway_traffic.gd` for gate spacing, trailers and the flight
cycle. Omit `--headless` to also check rendered instance transforms.

## Arcade runway routes

**6** starts parked. Start the game, hold **W** to accelerate and hold
**Down** to lift off. Wheels animate automatically. **7** starts facing the
field. Hold **S** on that route to engage the arcade landing assist and
continue braking to a stop. Steering or accelerating cancels the assist.
A hard impact, steep bank or leaving the strip while rolling ends the run.
Press **R** to retry. Check with `godot --headless -s tests/runway.gd`.

## Other Bay airfields

`sites.gd` stores offline threshold pairs in metres (+X east, +Z south).
The four [Oakland](https://www.airnav.com/airport/KOAK) runways and single
[Half Moon Bay](https://www.airnav.com/airport/KHAF) and
[San Carlos](https://www.airnav.com/airport/KSQL) runways use FAA runway end
coordinates and widths via AirNav, projected with `scenery/region/geo.py`
and rounded to decimetres. Runway lengths vary slightly with map scale.
These are arcade surfaces on the same leveled datum as SFO, not surveyed
gradients. Aprons, taxiways, operations and architecture are illustrative.

[Naval Air Station Alameda](https://www.bracpmo.navy.mil/BRAC-Bases/California/Former-Naval-Air-Station-Alameda/)
closed in 1997. KNGZ is a fictional reactivation. Its usable pavement follows
the remaining visible portions of 07/25 and 13/31 in the bundled USGS
`waterfront/port.jpg` aerial, not their full historical dimensions.

Each satellite airport has its own lamp batch. Pavement is visible up to
18 km away. Within 6 km the apron loads and flight activity follows SFO's
06:00–23:00 clock. Oakland has ten gates. Alameda parks 28 F-15E Strike
Eagles in two rows and flies four F-15EXs with retractable landing gear.
On approach the existing F-15 scenes start loading at 10 km. At 6 km the
apron batches the parked aircraft by mesh and starts the taxi circuit.
Half Moon Bay has a beacon instead of a tower. Both smaller fields use
single-engine trainers. Traffic is decorative and shares the strip with
the player at single-runway fields. Stand markings and ground support
vehicles are visual details, not a ground handling simulation.

A site of another city gets Alameda's kit with `"naval": true`. `"rows"` moves
its two lines of parked fighters, in metres from the middle of the ramp.

Run `godot --headless -s tests/airfield_life.gd` to check the campus meshes,
lighting, parked fleets and traffic circuits.

## Runway surfaces

The thresholds have reciprocal numbers and red entry boards; parallel
taxiways use yellow lines and blue lamps. The southern approaches use short
terrain extensions beyond the surveyed imagery. Run the headless scripts
`tests/airfield_ground.gd` and `tests/airfield_pavement.gd` for terrain
clearance, visibility, runway contact and lighting checks.
