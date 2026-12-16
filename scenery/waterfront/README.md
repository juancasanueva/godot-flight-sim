# Bay waterfront

The eight original Blender miniatures in `landmarks.glb` use the [terrain
frame](../README.md). Alcatraz includes the cellhouse, service buildings,
water tank, lighthouse and landing. The western Bay Bridge has twin
suspension spans, a trussed double deck and central anchorage; the eastern
span has an asymmetric fan and a curved approach. The Ferry Building adds
arcades, roof lights and a four-faced clock above its existing DataSF hall.
Pier 39, the waterfront wheel, fishing piers, yacht slips and Oakland's
container cranes are stylized, not a reconstruction of current operations.

The main volumes have oriented contact boxes stored in glTF extras. Small
details, cable runs, vehicles and ramps are decorative. Terrain, shorelines
and the aerial photographs can disagree, especially around docks. The
3,572 cars are instanced by district. Cars follow 1,446 straight blocks
and the main Bay Bridge decks, wrap at segment ends and follow shader
terrain elevations or fixed deck heights. They do not model traffic signals,
intersections or destinations.

## Data

- USDA, USGS The National Map: Orthoimagery,
  [USGSImageryOnly](https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer).
  Retrieved December 16, 2026. As in the [other insets](../terrain/README.md),
  256 px XYZ tiles at zoom 16 (~1.89 m/texel), mosaicked NW to SE with light
  sharpening and saved as quality-92 JPEGs. Inclusive tile ranges:
  `strait.jpg` x 10477–10491, y 25317–25321 (Alcatraz, northern waterfront);
  `port.jpg` x 10492–10507, y 25317–25331 (Yerba Buena, east span and port).
- City and County of San Francisco,
  [Streets – Active and Retired](https://data.sfgov.org/d/3psu-pn9h),
  [ODC PDDL](https://opendatacommons.org/licenses/pddl/1-0/), December 16,
  2026. The same [CSV](../lights/README.md) as the street lights, filtered
  to active STREETS class codes 2–4, 70–400 m long, with at most 1.8 m of
  deviation. The compressed resource stores endpoints, speed and a
  two-way flag. Lane offsets, speeds and vehicle density are artistic.

## Offline build and checks

The game uses the bundled resources. The models were generated through
Blender MCP's local code executor in an isolated offline Blender 5.3 process.
To rebuild directly from the project root (after Godot import for elevation):

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P scenery/waterfront/build.py
godot --headless -s scenery/waterfront/bake.gd -- /absolute/path/to/streets.csv
godot --headless --import
godot --headless -s tests/waterfront.gd
godot --fixed-fps 60 --audio-driver Dummy -s tests/waterfront.gd
```

The last check also compares two frozen traffic frames against one advanced
by 1.5 seconds, without clouds, landscape, landmarks or temporal jitter.
