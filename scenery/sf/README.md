# San Francisco and the Bay

`geo.gd` is the Bay's frame (Golden Gate midpoint at the origin, +X east, +Z
south, metres) expressed as zoom-12 tiles, so the survey compiler written for
New York and Paris can read it.

## Buildings (`city/`)

`north.res` and `south.res` hold 625,038 buildings and building parts from
OpenStreetMap, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
([ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)), through the
[OpenFreeMap](https://openfreemap.org) zoom-14 tiles of 2026-12-20. Heights in
San Francisco are mapped; most of those around the Bay are estimated from the
outline and the neighbourhood, and every finish is chosen by `styles.gd`.

Each building is stored in the 966 m cell that contains its centre as
`(corners, height, base)`, `(highest ground, lowest ground, finish)` and one
`(east, south, wall)` per corner. The wall flag tells the renderer which walls
face a street, which are blind party walls, and which are buried in a taller
neighbour and never drawn.

Three layers share those records:

- Buildings of 34 m or more form a permanent skyline, visible to 20 km.
- Every cell of San Francisco, and the large buildings elsewhere, has a plain
  shell for the distance.
- Near the camera, [the region](../region/README.md) replaces a cell's shell
  with full facades, parapets, gabled and hipped roofs, and instanced bay
  windows, cornices, Queen Anne gables, tiled fronts, chimneys, stair
  penthouses, solar racks and cooling plant (`fittings.gd`).

Everything surveyed is solid. `flight/obstacles.gd` asks `city.gd` for the
buildings in a 128 m square the first time something comes near it. Runways,
ramps and taxiways are kept clear when the pack is baked, and so are the plots
of the landmark models (`landmarks/reserves.gd`).

## Waterfront (`shore/`)

The terrain survey has one height every 30 m, far too coarse for a port. From
the Marina round to Richmond, the East Bay and the salt flats of the south,
`shore.res` holds the mapped edge instead, from the same map tiles:

- A signed distance field, 7.5 m apart. Both terrain shaders cut the ground
  along it, and `bay.gd` uses it to tell water from land for contact.
- Patches of terrain levelled at 3 m behind the edge and below the piers.
- Meshes: sea walls, riprap, marsh banks, piers on piles and marina docks,
  with 13,663 moored boats. Docks, narrow piers and boats have no contact.
- Lakes, shaded as water where they lie in the terrain.

Ocean Beach, the Golden Gate, Marin and the islands outside that line
(`PORT` in `port.gd`) keep the natural slope and the surf. The map, the
charts and the sea bed still use the original elevation (`Bay.RELIEF`).

```sh
godot --headless --path . -s scenery/sf/shore/bake.gd -- /absolute/path/to/tiles
godot --headless --path . -s tests/sf_shore.gd
```

Bake the shore before the buildings: they stand on the levelled quays.

## Life (`life/`)

- `rails.res` holds the mapped tracks: 32 km of streetcar and cable car lines,
  76 km of Muni Metro and light rail, 94 km of BART above ground and 207 km of
  railway, with their track beds and viaducts.
- `life.gd` runs 182 trains on them, five regattas in the Bay and the sea
  lions of Pier 39. Each pose depends on the clock alone, so replays and
  photographs repeat it.
- 866 date palms line the Embarcadero, King Street, Dolores Street and the
  Avenue of the Palms on Treasure Island, clear of lanes and rails.

None of it has contact.

```sh
godot --headless --path . -s scenery/sf/life/bake.gd -- /absolute/path/to/tiles
godot --headless --path . -s tests/sf_life.gd
```

## Landmarks (`landmarks/`)

`landmarks.gd` places the 66 models of the [Blender kits](../../models/sf/README.md)
and registers their contact shapes. `reserves.gd` lists where each one stands
and the ground it needs; buildings whose centre falls inside a plot are left
out of the survey, and so are those under the two big bridges.

### Rebuild

Download the zoom-14 tiles x 2612-2631, y 6320-6347 as `x-y.pbf` into a folder
outside the project, then run from the project root:

```sh
godot --headless --path . -s scenery/sf/city/bake.gd -- /absolute/path/to/tiles
godot --headless --path . -s tests/sf_city.gd
godot --headless --path . -s tests/offline_blocks.gd
```

Bake again after changing the terrain, the airfields, the styles or the
landmark plots: ground heights and finishes are stored with each building.
