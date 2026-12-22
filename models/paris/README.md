# Paris landmark kit

Godot imports the four kits directly. Blender is only needed to rebuild this
original flight-scale artwork.

| Kit | Contents |
|---|---|
| `landmarks.glb` | Eiffel Tower, Arc de Triomphe, Louvre pyramid, Tour Montparnasse, Luxor obelisk, 39 crossings of the Seine (each arm at an island counts separately), three A1 flyovers at Porte de la Chapelle, a car and switchable lights |
| `monuments.glb` | Notre-Dame, Sacré-Cœur, Panthéon, Dôme des Invalides, Madeleine, Palais Garnier, Grand and Petit Palais, Musée d'Orsay, Sainte-Chapelle, Tour Saint-Jacques, the July and Vendôme columns, Moulin Rouge and its sails |
| `modern.glb` | Grande Arche, Centre Pompidou, Géode, Fondation Louis Vuitton, Philharmonie, Stade de France, Parc des Princes |
| `life.glb` | Sightseeing boat, barge, floating restaurant, Alpha Jet, tethered balloon |

The survey and renderer share the anchors in
`scenery/paris/landmarks/reserves.gd`. Road alignments and ramp control
points: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
(ODbL), via [OpenFreeMap](https://openfreemap.org/). There are no imported
third-party meshes. Lattice members, lights and sculpture are stylized.
Bridge crowns are 10 m above the simulation's river datum, lower on spans
under 90 m, with wider navigation openings for the two boat lanes. Ramps follow selected links,
not the entire interchange. Contact volumes approximate the major solids,
vaults and decks, not individual braces, lamp posts or carvings.

The Luxor obelisk at Place de la Concorde has a 23 m tapered monolith
with a gilded tip on a 6 m stepped pedestal. Its exported height and
half-width pairs also define the collision profile.

The `monuments.py` and `modern.py` kits follow mapped footprints and published
heights, simplified for flight. Each model carries its anchor, heading and
contact shapes as extras: `solids` are boxes and `drums` are elliptical rings,
so the Grande Arche and the stadium bowls stay open. The survey drops the mapped
footprints they replace, listed in `scenery/paris/landmarks/outlines.json` as
longitude, latitude and a ring of offsets in metres. Boats, the flypast and the
balloon have no contact.

## Rebuild

`payload.sh` prints the complete Blender script of one kit: the shared NYC mesh
primitives, any table it needs from the survey, and its generator. Use a fresh
factory-startup Blender 5.3 for each kit, never a scene containing work.

- Without a window, from the repository root:

  ```sh
  for kit in landmarks monuments modern life; do
      models/paris/payload.sh $kit > "/tmp/$kit.py" && \
          blender -b --factory-startup --offline-mode --python-exit-code 1 --python "/tmp/$kit.py" || break
  done
  ```

- Or start a disposable Blender from the repository root with the Blender MCP
  add-on on a private loopback port, and send the printed script as the `code`
  argument of `execute_blender_code`. Close it without saving.

Either way the script replaces the GLB and reports object and vertex counts.
Then reimport, preserving names and extras: Godot reads the exported anchors,
pier stations, tower section and flyover routes for traffic and collision.
Repeat the [survey bake](../../scenery/paris/terrain/README.md) after moving an
anchor or a bridge. Run `godot --headless --path . -s tests/paris_landmarks.gd`,
and repeat it without `--headless` to check vehicle motion and replay.
