# Street lighting

The 4 m single-channel light atlas follows 15,294 active centerlines in selected
road layers from [Streets – Active and Retired](https://data.sfgov.org/d/3psu-pn9h),
City and County of San Francisco, December 2026 snapshot,
[ODC PDDL](https://opendatacommons.org/licenses/pddl/1-0/).
Spacing, brightness and color of lamps are artistic. The texture is projected
onto the terrain, not a survey of lamp locations or elevated road geometry.
The atlas is linear data: keep mipmaps on and sRGB conversion off.

Optional rebuild from the project root (check that the CSV isn't truncated
if the source grows; preserve the pinned snapshot for an identical result):

```sh
curl -fL 'https://data.sfgov.org/resource/3psu-pn9h.csv?$limit=50000' -o /tmp/streets.csv
godot --headless -s scenery/lights/bake.gd -- /tmp/streets.csv res://scenery/lights/streets.png
godot --headless --import
```
