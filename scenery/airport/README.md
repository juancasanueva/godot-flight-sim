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
  ([public domain data](https://ourairports.com/data/)). Surface markings,
  taxiways, lights, buildings, vehicle paths and traffic are artistic.
  Buildings and traffic here are decorative, not collision models.

The terminal ring, concourses, jet bridges, hangars, tower and fictional
commuter are original Blender art, exported through the local Blender MCP
addon in a fresh offline background session. To regenerate from the root:

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P scenery/airport/build.py
godot --headless --import
godot --headless -s tests/airport.gd
```

This is a fictional arcade environment, not for navigation.

## Arcade runway routes

**6** starts parked. Start the game, hold **W** to accelerate and hold
**Down** to lift off. Wheels animate automatically. **7** starts facing the
field. Hold **S** on that route to engage the arcade landing assist and
continue braking to a stop. Steering or accelerating cancels the assist.
A hard impact, steep bank or leaving the strip while rolling ends the run.
Press **R** to retry. Check with `godot --headless -s tests/runway.gd`.
