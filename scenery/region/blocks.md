# Offline Bay buildings

The bundled `blocks.res` adds 418,032 building exteriors in 957 occupied
cells outside the [DataSF survey](../buildings/README.md). It reserves the
surveyed city and islands, Alcatraz and the SFO airfield for existing scenery.
The resource is derived from the Geofabrik Northern California GeoPackage,
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
([ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)).

Each footprint belongs to the cell containing its mean vertex position.
The worker builds complete shells on demand, even at cell edges. Roofs,
facades and lit windows use the same procedural textures as online scenery.
Heights are estimates from building use, footprint area and location, not
survey measurements. Small structures and interior courtyards are omitted.
These meshes are visual detail, not collision geometry.

## Rebuild from a local extract

Run from the repository root with Python 3 and Godot 4.8. The intermediate
file goes outside the project. Neither baking nor flying needs a connection.

```sh
work=$(mktemp -d)
python3 scenery/region/bake_blocks.py /absolute/path/to/norcal.gpkg "$work/buildings.bin"
godot --headless --path . -s scenery/region/bake_blocks.gd -- "$work/buildings.bin"
godot --headless --path . -s tests/offline_blocks.gd
```

The Godot packer takes exactly one input path and writes to
`scenery/region/blocks.res`. Missing or extra arguments exit with code 2
before opening files. An unreadable input exits with code 1.

The `cells` dictionary uses zero-based zoom-15 cell coordinates from the
northwest. Each packed array repeats a (vertex count, height) pair followed
by that many (east, south) points in world metres, snapped to 25 cm. The
`origins` dictionary provides local frames for precise polygon calculations.
