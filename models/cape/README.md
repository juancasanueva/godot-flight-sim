# Cape Town landmarks

Godot imports `landmarks.glb`, `newlands.glb`, `uct.glb` and `harbour.glb` directly. Site IDs, the Castle of Good Hope
perimeter, lane curves and pier positions travel as glTF extras. The models
are original; footprints, the Table Mountain cableway and Foreshore freeway
alignments are derived from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
(ODbL), via [OpenFreeMap](https://openfreemap.org/).

## Rebuild with Blender MCP

1. From the repository root, use a disposable Blender 5.3 factory session
   with the local Blender MCP add-on. Use offline mode, telemetry disabled
   and a private transport. Never run this in an active project.
2. Concatenate the output below and pass it as one `code` argument to
   Blender MCP's `execute_blender_code`. This replaces the GLB and reuses
   NYC mesh primitives, Rio's deck builder and the Paris sedan.

   ```sh
   sed '/^stone = paint/,$d' models/nyc/landmarks.py
   sed -n '/^const BRIDGES := /,$ { s/^const BRIDGES := /bridges = /; p; }' scenery/cape/landmarks/reserves.gd
   sed '/^def christ/,$d' models/rio/landmarks.py
   sed -n '/^road = paint/,/^def crossing/{ /^def crossing/!p; }' models/rio/landmarks.py
   sed -n '/^box(trim, 0, 0, .59, 4.3/,/^mesh("Sedan")/p' models/paris/landmarks.py
   cat models/cape/landmarks.py
   ```

3. Close the disposable instance without saving, reimport in Godot and run
   `godot --headless --path . -s tests/cape_landmarks.gd`. Repeat with
   `--display-driver wayland` instead of `--headless` to verify vehicle motion.

### Newlands Stadium

`newlands.glb` has its own, shorter payload. Submit it the same way, in
another fresh session started from the repository root:

```sh
sed '/^stone = paint/,$d' models/nyc/landmarks.py
cat models/cape/newlands.py
```

It also runs under `BLENDER_MCP_SAFE_MODE`, which rejects lambdas and
functions passed as arguments.

### University of Cape Town

`uct.glb` holds Upper Campus: Sarah Baartman Hall, Jammie Steps and 41 mapped
buildings around them. Submit it like Newlands, with `models/cape/uct.py` as
the second file. Its `plots` extra lists each outline with its ground and roof
heights, and `courts` the open quads. These define contact and tell the
[terrain bake](../../scenery/cape/terrain/README.md) which survey buildings to
leave out, so import the model and repeat the bake after changing `PLOTS`.

### Harbour

`harbour.glb` holds the container terminal's cranes, the Cape Wheel, the V&A
Clock Tower and Zeitz MOCAA. Submit it with `models/cape/harbour.py` as the
second file. `heading` and `solids` give each model's bearing and contact
boxes. The game adds the containers, a berthed freighter and the wheel's turn.

## Flight-scale approximations

Newlands is the rugby ground, not the neighbouring cricket ground. Its
outline, pitch and heading follow OpenStreetMap. Stand heights, tiers and
colours are estimates from photographs, without sponsor branding. The
exported `outline` and `stands` sections also define contact: you can fly
into the open bowl and beneath the roof edges.

UCT's outlines, courtyards and covered walks come from OpenStreetMap; ground
levels come from the terrain bake. The hall has the
[six columns that were built](https://news.uct.ac.za/article/-2004-10-11-campus-landmarks-plot-birth-and-growth-of-a-university),
not the ten first planned, and the walls carry the same article's Virginia
creeper. Storeys, roof shapes, tile, colours and the hall's elevations are
estimates. Contact treats each hall as solid up to its highest ridge. Steps
and hedges have no contact.

Harbour positions and the silo's footprint come from OpenStreetMap, and the
terminal follows the quay in the terrain bake. Crane numbers and colours,
container stacks, building heights and details are estimates.

DHL Stadium has an open saddle roof and striped pitch. Fort contact uses the
bastion perimeter and bell tower, not the individual courtyards. The twin
cable cars follow the sagging ropes in opposite directions between raised
platforms. The Foreshore models cover two elevated carriageways across the
rail yard, not every interchange link. Traffic wraps at their ends. The
terrain bake and the model share `scenery/cape/landmarks/reserves.gd`;
rebake the terrain if the footprints or routes move. Collision excludes
cables, lampposts, vehicles and fine ornament.
