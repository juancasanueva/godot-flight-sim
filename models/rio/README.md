# Rio landmark kit

Godot imports `landmarks.glb` directly. It includes Cristo Redentor and its
chapel, the Rio–Niterói crossing with two Caju ramps, and two cableway
sections between Praia Vermelha, Morro da Urca and Pão de Açúcar.

`wonders.glb` adds the Maracanã, the Sambadrome, the Museum of Tomorrow, the
Metropolitan Cathedral, the Arcos da Lapa, the Niterói Contemporary Art Museum,
the Rio Star wheel and the Nilton Santos Stadium. `shore.glb` holds the small
parts that repeat along the beaches: parasol, bather, kiosk, lifeguard post,
hang glider and paraglider.

The road and cableway alignments are derived from © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright) (ODbL) via
[OpenFreeMap](https://openfreemap.org/). The artwork is original. The
Blender payload reuses the NYC mesh primitives and Paris sedan.

## Rebuild with Blender MCP

1. From the repository root, start a disposable factory-startup Blender
   5.3 instance with the MCP add-on on a private loopback port. Use offline
   mode with telemetry and update checks off. Never use a working scene.
2. Concatenate the following output and submit it as one `code` argument
   to Blender MCP's `execute_blender_code` tool. This replaces the GLB.

   ```sh
   sed '/^stone = paint/,$d' models/nyc/landmarks.py
   sed -n '/^const BRIDGES := /,$ { s/^const BRIDGES := /bridges = /; p; }' scenery/rio/landmarks/reserves.gd
   sed '/^christ()$/q' models/rio/landmarks.py
   sed -n '/^box(trim, 0, 0, .59, 4.3/,/^mesh("Sedan")/p' models/paris/landmarks.py
   sed '1,/^christ()$/d' models/rio/landmarks.py
   ```

3. Close that Blender instance without saving. Reimport the GLB, preserving
   node names and extras. Run `godot --headless --path . -s tests/rio_landmarks.gd`;
   repeat without `--headless` to check the moving MultiMesh vehicles.

The other two kits each need their own fresh Blender instance. Submit the
output of one line at a time, then close Blender and reimport:

```sh
{ sed '/^stone = paint/,$d' models/nyc/landmarks.py; cat models/rio/wonders.py; }
{ sed '/^stone = paint/,$d' models/nyc/landmarks.py; cat models/rio/shore.py; }
```

## Flight-scale approximations

The kit in `wonders.py` follows mapped footprints and approximate heights,
simplified for flight. Each model carries its anchor, heading and contact
shapes as extras: `solids` are boxes and `drums` are elliptical rings, so a
stadium stays open in the middle. Mapped footprints that a model replaces are
listed in `scenery/rio/landmarks/outlines.json`. The wheel turns once every
five minutes. Beach life, kiosks and gliders have no contact.

The renderer and survey share the geographic clearances in
`scenery/rio/landmarks/reserves.gd`. The crossing has a 300 m central opening
at 70 m deck height. Exported paths and pier positions drive vehicle motion
and approximate contact. The two ramps represent selected highway links,
not the full interchange. Station platforms compensate for the terrain grid.
Contact includes the major structures and moving cabins but not the cables,
lamp posts, individual railings or carvings.
