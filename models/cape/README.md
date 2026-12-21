# Cape Town landmarks

Godot imports `landmarks.glb` and `newlands.glb` directly. Its site IDs, Castle of Good Hope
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

## Flight-scale approximations

Newlands is the rugby ground, not the neighbouring cricket ground. Its
outline, pitch and heading follow OpenStreetMap. Stand heights, tiers and
colours are estimates from photographs, without sponsor branding. The
exported `outline` and `stands` sections also define contact: you can fly
into the open bowl and beneath the roof edges.

DHL Stadium has an open saddle roof and striped pitch. Fort contact uses the
bastion perimeter and bell tower, not the individual courtyards. The twin
cable cars follow the sagging ropes in opposite directions between raised
platforms. The Foreshore models cover two elevated carriageways across the
rail yard, not every interchange link. Traffic wraps at their ends. The
terrain bake and the model share `scenery/cape/landmarks/reserves.gd`;
rebake the terrain if the footprints or routes move. Collision excludes
cables, lampposts, vehicles and fine ornament.
