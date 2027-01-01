# Skyline Flight models

The original Skyline Flight models are visual-only artwork. The jet is an unarmed interpretation
with a fictional Pacific Haze livery. The Golden Gate Bridge uses exaggerated
cable thickness and custom approaches for visibility at flight distances.
Neither asset is a survey or an engineering model.

## Playing from a clone

Open the project in Godot 4.8 and let it finish importing. The game-ready
GLBs under `models/local/` are tracked in Git, despite the directory name.
They contain the aircraft, equipment and carrier textures. Godot extracts
the images on each machine; those generated copies are not tracked.

The download and Blender steps below are **only for rebuilding or replacing
artwork**, not for playing. Some third-party assets are marked noncommercial
or share-alike. Check the source credits and terms before redistributing.

## Civilian air traffic

The two **Bay Air** flights use [Regional.blend](source/Regional.blend).
The three **Bay Rescue** helicopters use [Helicopter.blend](source/Helicopter.blend).
Keep the helicopter body at the origin and each rotor centred on its own
shaft. Godot reads both pivot positions from the export and spins the
rotors with the flight clock. The builders replace both the editable
sources and game-ready GLBs.

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/regional.py
blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/helicopter.py
godot --headless --import
godot --headless -s tests/tides.gd
```

For parked aircraft, transfers and runway traffic, see the
[SFO rebuild instructions](../scenery/airport/README.md#rebuild-the-airport-models).

## Bay ferries

The four BayLink routes share the **Tideline** catamaran in `ferry.glb`.
Open [Ferry.blend](source/Ferry.blend) to inspect its materials. Edit
[ferry.py](ferry.py) to rebuild both files. The export packs window and
navigation light tags into vertex alpha for the harbor paint shader.

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/ferry.py
godot --headless --import
godot --headless -s tests/harbor.gd
```

## Bay freighters

The two ships in `freighters.glb` use one mesh each. Open
[Freighters.blend](source/Freighters.blend) to inspect them side by side.
The [builder](freighters.py) centres both meshes at the waterline and
bakes material colours and finish codes into the vertex colours for the
[ship shader](../scenery/harbor/freighter.gdshader). Rebuilding overwrites
the Blender file and GLB, so make permanent changes in the builder.

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/freighters.py
godot --headless --import
godot --headless -s tests/harbor.gd
```

## Flight crew

One pilot sits in every seat of every aircraft: a scanned person in a flight suit,
with G-suit, survival vest, harness, helmet, mirrored visor and oxygen mask
modelled and laid on the body by script. The aircraft exports supply seat and
neck pivots, and the flight rig puts the meshes of `aircrew.glb` there, so
existing local aircraft need no reimport. In the hangar, press **2** for the
canopy view and **U** to show or hide the crew.

`SEATS` and `REAR_SEATS` in [trim.gd](../flight/airframe/trim.gd) say how far each
seat reclines and where the pilot rests in it. The hose of the mask stays plugged
in at the chest while the head turns: `pilot_gear.gdshader` bends it by the
second UV. Enemy fighters are one baked mesh each and get the same person in the
same seat from [fighter.gd](../flight/missions/fighter.gd). `tests/aircrew.gd`
checks all of this in every aircraft.

To regenerate models, textures and `source/Aircrew.blend` from the project root:

```sh
WORK=/path/for/steps blender -b --factory-startup --offline-mode --python-exit-code 1 \
  -P models/aircrew.py -- /path/to/Microsoft-Rocketbox /path/to/ambientcg
godot --headless --import
godot --headless -s tests/aircrew.gd
```

Add `mesh`, `bake` or `look` for one step; `mesh` and `look` reuse the last bake.
The modules in `models/pilot/`:

| File | Holds |
| --- | --- |
| `figure.py` | poses in the seat and under the parachute |
| `gear.py` | G-suit, vest, harness, badges and kneeboard |
| `helmet.py` | shell, visor, mask and hose |
| `kit.py` | straps, panels and hoses that follow the body |
| `sheet.py`, `art.py` | baked and painted textures, badges |

The body is Construction_Male_03 and the face Construction_Male_07 of
[Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox), MIT
licence, included as `hangar/crew/LICENSE-Rocketbox.txt`. Wear and grain come from
the [ambientCG](https://ambientcg.com) scans of the hangar vehicles (CC0). Badges,
names and all gear are original.

## Ejection

`ejection.glb` holds the pilot on full legs, seated and hanging, the ejection
seat and a 28-gore parachute. All four share the pilot's chest as origin. The
pilots come from `source/Aircrew.blend`, so run `aircrew.py` first:

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/ejection.py
godot --headless --import
```

## Hangar 07

Everything in `models/hangar/` is bundled. It is built from scans by scripts, so
change the scripts instead of the GLBs. Run the commands from the project root,
then `godot --headless --import`. Set a scratch folder outside the repository first:

```sh
WORK=~/hangar-work; mkdir -p "$WORK"
B="blender -b --factory-startup --offline-mode --python-exit-code 1 -P"
```

| Part | Files | Drawn by |
|---|---|---|
| Building, benches, equipment | `hall/` | `flight/director/stage.gd`, `flight/director/hall/` |
| Ground crew | `crew/` | `flight/director/crew.gd` |
| Tow tractor, scissor lift, ladder and chocks | `vehicles/` | `flight/director/service.gd`, `boarding.gd` |

### Building and light

```sh
python3 -I models/hangar/sources.py "$WORK/scans"           # Poly Haven, about 170 MB
$B models/hangar/hall.py -- "$WORK/scans" "$WORK/hall.blend"
$B models/hangar/hall_sheets.py -- "$WORK/scans" "$WORK/layers.json"
for part in lamps day sun door; do
  $B models/hangar/hall_light.py -- "$WORK/hall.blend" bake $part ALL 64
  $B models/hangar/hall_light.py -- "$WORK/hall.blend" view $part 128
done
$B models/hangar/hall_light.py -- "$WORK/hall.blend" pack
```

Light is baked in four parts: lamps, daylight, low sun and open doors. The game
mixes them for each mood, so a new mood needs no new bake. After moving a piece,
bake its object again (`bake lamps GalleryPort,Signs 64`), and `Floor` and `Shell`
too if its shadow falls there. The scan sheets hold 6 × 6 pictures; more than 36
need other slices in the import settings.

The shade under the aircraft is not baked. `flight/director/contact.gd` measures
each aircraft from below and from above when it is chosen, then follows the light
of the lamps and the walls past it.

### Ground crew

```sh
$B models/hangar/crew.py -- /path/to/Microsoft-Rocketbox /path/to/polyhaven-models
```

`crew.py` needs five avatars and five clips of Microsoft Rocketbox, and the Poly
Haven models `ratchet_wrench`, `clipboard` and `flathead_screwdriver`. Its header
describes the folders. Add a role (`marshaller`, `inspector`, `mechanic`, `driver`,
`fitter`) or `kit` to build only that part.

### Vehicles, ladder and chocks

```sh
export SCANS="$WORK/ambientcg" WORK
for name in tractor lift boarding; do
  $B models/hangar/vehicles.py -- $name mesh bake
  $B models/hangar/vehicles.py -- $name look
done
```

`SCANS` holds one folder for each ambientCG scan (1K JPG) that
`vehicles_surface.py` lists. Run `look` in a process of its own, as shown: the
steps together need several gigabytes. Keep the wheel, scissor and `Seat` pivots
where they are, because `service.gd` turns them and seats the driver there.

### Sources

- Equipment, surfaces, hand tools and the airfield beyond the doors:
  [Poly Haven](https://polyhaven.com), [CC0](https://polyhaven.com/license).
  `sources.py` lists every asset.
- People and their recorded movement: [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox),
  MIT licence, included as `hangar/crew/LICENSE-Rocketbox.txt`. The avatars are
  Construction_Male_02, 03, 06, 08 and Construction_Female_01, with new cloth,
  vests, ear defenders and tools.
- Building, vehicles, ladder and chocks: original models. The wear of the vehicles
  comes from [ambientCG](https://ambientcg.com) scans,
  [CC0](https://docs.ambientcg.com/license/).

## Campaign

`models/campaign/` holds what fights and what is fought for in TOTAL WAR: about thirty
vehicles and installations, each with its burnt wreck or ruin. All of it is bundled,
original and built by scripts, so change the scripts instead of the GLBs.

| File | What it holds | Scripts |
|---|---|---|
| `red_air` | Air defence of the invader: launchers, radars, guns, command post | `red_air*.py` |
| `red_army` | Tank, carriers, howitzer, rockets and trucks of the invader | `red_army*.py` |
| `blue` | Vehicles and missile batteries of the defenders | `blue*.py` |
| `site` | Shelters, hangars, tower, tanks, depots, radar mast, bunkers | `site*.py` |

Each family is one GLB with one sheet of 4096 (`.webp`, `_normal.webp`, `_orm.webp`).
Set `B`, `WORK` and `SCANS` as for the [hangar vehicles](#vehicles-ladder-and-chocks), then:

```sh
for name in red_air red_army site; do $B models/campaign/$name.py -- mesh bake look; done
$B models/campaign/blue.py -- mesh bake
$B models/campaign/blue.py -- look
```

Run `mesh` and `bake` together, then `look`: cutting the bodies does not give the
same sheet twice. The game finds things by node name: `<Name>` stands on the
ground and faces -Z, `<Name>Turret` or `<Name>Dish` turns about its own Y axis, and
`<Name>Wreck` takes the place of both. `flight/campaign/roster.gd` lists the names.

The wear comes from [ambientCG](https://ambientcg.com) scans,
[CC0](https://docs.ambientcg.com/license/): those of `hangar/vehicles_surface.py` and
of `COLOURS` in `site_paint.py`.

## Bundled range models

The three GLBs in `models/range/` include their textures and import with the
game. No separate downloads are needed for **15 · SF Bay range**.

- [QinetiQ Banshee Flight Military Drone](https://sketchfab.com/3d-models/qinetiq-banshee-flight-military-drone-af7b7cdb9f524420a0e4f533388c8360)
  by Muhamad Mirza Arrafi ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
  The game reorients the model and scales it to the practice target's 24 m length.
- [Strike Fighters tanks pack](https://sketchfab.com/3d-models/strike-fighters-tanks-pack-09d9e877167d4124adff9eb7b0410956)
  by 42manako ([CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/),
  **noncommercial**). The game selects the T-62 and T-72 and fits each to a pontoon.
- [T-22](https://sketchfab.com/3d-models/t-22-3e6572a1dcee4ab3b252a67a60d5d6f7)
  by ThomasBeerens ([CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/),
  **noncommercial**). Both crossing ships use the same hull and fittings,
  reoriented to face forward without the source scene's studio lights.

All three files are unchanged from the supplied downloads. The game adds damage
shading at runtime and uses the transformed meshes for hit detection.

## Controllers

The stick and the gamepad of **F2 → Joystick** are original models without
brand names. The stick has the controls of a CH Fighterstick in their places.
Parts that move are separate objects with their origin where they turn.

```sh
blender -b --factory-startup -P models/controls/build.py
```

## Local Flanker

Install the single-seat Su-35 from the project root using the original
Blender file with packed textures:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  "$HOME/Downloads/sukhoi-su-35-fighter-jet-free/source/SU-35.blend" \
  --python-exit-code 1 -P models/import_flanker.py
godot --headless --import
BAY_REQUIRE_FLANKER=1 godot --headless -s tests/flanker.gd
```

Press **Tab**, then select **Su-35**. The importer keeps the original
paint, separates the landing gear and adds the bundled pilot. It writes
`models/local/flanker.glb` without saving the source scene.

For the optional Su-35 loadout, copy the original pack into the same local
directory. No changes to the aircraft or the downloaded GLB are needed.

```sh
cp -n "$HOME/Downloads/russian_weapon_pack.glb" models/local/
godot --headless --import
BAY_REQUIRE_STORES=1 godot --headless -s tests/flanker_loadout.gd
```

Press **5** in the [hangar](../flight/director/README.md#hangar-07) to preview
four mirrored pairs. These are cosmetic combinations, not a compatibility
simulation. Without the pack the original Su-35 remains available.

Source: [Russian weapon pack](https://sketchfab.com/3d-models/russian-weapon-pack-af00b7135a184ecfb2812a0e54458a8a)
by Rhine_Lab_Muelsyse, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The game repositions, rotates and scales the meshes and pairs the separate
glass with its body. LASM uses the pack's generic label.

## Local MiG-29

Install the single-seat MiG-29 from the original GLB. From the project root:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_fulcrum.py -- \
  "$HOME/Downloads/mig-29_-_fighter_jet_-_free.glb"
godot --headless --import
BAY_REQUIRE_FULCRUM=1 godot --headless -s tests/fulcrum_model.gd
```

Press **Tab** and select **MiG-29**. For loadouts, install the same
[Russian weapon pack](#local-flanker) as the Su-35 and press **5**.
The MiG uses all three original pylon pairs: the inner and middle pairs
come from the rails mesh, the outer pair from the airframe.

Source: [MiG-29 - Fighter Jet - Free](https://sketchfab.com/3d-models/mig-29-fighter-jet-free-0a21787096244220b246ec8747e7b09c)
by [bohmerang](https://sketchfab.com/bohmerang),
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The converter rescales and aligns the model, rigs the landing gear and
lights, adjusts HUD transparency and adds the bundled pilot. It writes
`models/local/fulcrum.glb` and leaves the download unchanged.

### Surfaces of the baked cockpits

`interior/light/relief.webp` and `interior/light/wear.webp` are made from scans of
[ambientCG](https://ambientcg.com), released under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/):
[Leather037](https://ambientcg.com/a/Leather037), [Leather026](https://ambientcg.com/a/Leather026),
[Plastic018B](https://ambientcg.com/a/Plastic018B), [Fabric061](https://ambientcg.com/a/Fabric061),
[Metal009](https://ambientcg.com/a/Metal009), [Metal048B](https://ambientcg.com/a/Metal048B),
[PaintedMetal002](https://ambientcg.com/a/PaintedMetal002),
[Fingerprints009](https://ambientcg.com/a/Fingerprints009),
[Scratches003](https://ambientcg.com/a/Scratches003), [Scratches005](https://ambientcg.com/a/Scratches005),
[SurfaceImperfections001](https://ambientcg.com/a/SurfaceImperfections001) and
[SurfaceImperfections015](https://ambientcg.com/a/SurfaceImperfections015).
The words on `interior/light/*_print.webp` are set in [Inter](https://rsms.me/inter/)
([SIL Open Font License 1.1](https://openfontlicense.org)), which comes with Blender.
`interior/light/fleece.webp`, the sheepskin of the F-16 seat, is drawn by
`interior/fleece_map.py`, and `interior/light/waffle.webp`, the cloth of the Typhoon seat, by
`interior/waffle_map.py`. The game needs none of the downloads.

## Local YF-23 Black Widow II

Press **Tab** and select **YF-23**. The bundled Black Widow II flies clean
and requires no external weapon pack.

To rebuild `models/local/widow.glb` from the original seven-part GLB, run
from the project root:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_widow.py -- \
  "$HOME/Downloads/yf-23_black_widow_ii_-_fighter_jet_-_free.glb"
godot --headless --import
BAY_REQUIRE_WIDOW=1 godot --headless -s tests/widow_model.gd
```

Source: [YF-23 Black Widow II - Fighter Jet - FREE](https://sketchfab.com/3d-models/yf-23-black-widow-ii-fighter-jet-free-f61b51dbfb684db6acf14435bac8cd3c)
by [bohmerang](https://sketchfab.com/bohmerang),
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The converter rescales and aligns the aircraft, separates the canopy
and frame from the windscreen, rigs the landing gear, extends the nose
strut and adds the bundled pilot. It leaves the download unchanged.

## Local Su-57 Felon

Install the single-seat Su-57 from the original eight-part GLB. From the
project root, run:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_felon.py -- \
  "$HOME/Downloads/sukhoi_su-57_felon_-_fighter_jet_-_free.glb"
godot --headless --import
BAY_REQUIRE_FELON=1 godot --headless -s tests/felon_model.gd
```

Press **Tab** and select **Su-57**. The Felon flies clean, with no
external stores or weapon pack required.

Source: [Sukhoi Su-57 Felon - Fighter Jet - Free](https://sketchfab.com/3d-models/sukhoi-su-57-felon-fighter-jet-free-59995d6f34ba4bb7990195be3a745fc5)
by [bohmerang](https://sketchfab.com/bohmerang),
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The converter rescales and aligns the airframe, separates the moving
canopy from the fixed windscreen, rigs the landing gear and lights,
extends the nose strut and adds the bundled pilot. It writes
`models/local/felon.glb` and leaves the download unchanged.

## Local MiG-21bis

The bundled `models/local/fishbed.glb` is the last production version. The
download has its landing gear folded inside as loose pieces. Two scripts lower
it, finish it and join it to the airframe. `WORK` is any scratch directory,
`SCANS` the one with the surface scans of the [hangar vehicles](#vehicles-ladder-and-chocks):

```sh
model="$HOME/Downloads/1972_mig-21bis.glb"
WORK=/tmp/fishbed SCANS=/tmp/scans blender -b --factory-startup --offline-mode \
  --python-exit-code 1 -P models/fishbed/gear.py -- "$model" mesh bake look
WORK=/tmp/fishbed blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_fishbed.py -- "$model"
godot --headless --import
godot --headless -s tests/fishbed_model.gd
```

Always run `mesh`, `bake` and `look` together: the sheets are packed anew each time.

Source: [1972 MiG-21bis](https://sketchfab.com/3d-models/1972-mig-21bis-0fdbda95ec1a4121863fff5065c2fc51)
by OUTPISTON. The adapted model retains the original
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) license
(**noncommercial, share alike**). Tyres, hoses, clamps, bolts, chrome, the
furniture of the wells and all paint of the gear are made here. Each leg, strut,
link, ram, rod and door is a node with its hinge at the origin;
`flight/airframe/fishbed_gear.gd` moves them. The download stays unchanged.

The download calls its whole skin a mirror: the roughness in its eight sheets is zero.
`models/fishbed/finish.py` draws it from their metal and their colour, so that lacquered
aluminium is dull, paint duller and grime the dullest. The import runs it at its end; it
can also treat the bundled model in place, without the download:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/fishbed/finish.py
godot --headless --import
```

`models/local/fishbed_stores.glb` holds its weapons and the inner pylon: R-60M
on one rail and in pairs, R-3S, R-3R, R-13M, UB-16, UB-32, S-24, FAB-250,
FAB-500 and the 800 l tank. They are drawn from scratch, with their paint,
after published lengths and diameters; no download is needed:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/fishbed_stores.py
godot --headless --import
godot --headless -s tests/fishbed_loadout.gd
```

The 490 l tank, the outer pylon and the centre pylon come from the model of the jet.

## Local Dassault Rafale M

The bundled `models/local/rafale.glb` is the naval version, with its launch
bar and tail hook. To rebuild it from the download, run from the project root:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_rafale.py -- \
  "$HOME/Downloads/dassault_rafale_m_-_fighter_jet_-_free.glb"
godot --headless --import
godot --headless -s tests/rafale_model.gd
```

Source: [Dassault Rafale M - Fighter Jet - Free](https://sketchfab.com/3d-models/dassault-rafale-m-fighter-jet-free-0abf2465adb04bc8bc638688fa54ce21)
by [bohmerang](https://sketchfab.com/bohmerang). The adapted model retains
the original [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
license (**noncommercial, share alike**). The converter aligns the airframe,
stands it on its wheels, fits the pilot, cuts the elevons out of the wing and
rigs the canopy, canards, rudder, hook, landing gear with its doors and lights.
One of its drop tanks becomes a store. It leaves the download unchanged.

`models/local/rafale_stores.glb` holds its other weapons and pylons: Meteor,
three AASM on their rack, Exocet and SCALP. They are drawn from scratch, with
their paint, after published lengths and diameters; no download is needed:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/rafale_stores.py
godot --headless --import
godot --headless -s tests/rafale_loadout.gd
```

MICA and Magic 2 come from the file of the Mirage 2000, GBU-12, GBU-24 and the
targeting pod from the shared packs.

## Local Dassault Mirage 2000

The bundled `models/local/mirage.glb` has all eight original pylons. The
hangar adds the stores separately. To rebuild it from the download, run
from the project root:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_mirage.py -- \
  "$HOME/Downloads/dassault_mirage_2000_-_fighter_jet_-_free.glb"
godot --headless --import
godot --headless -s tests/mirage_model.gd
```

Source: [Dassault Mirage 2000 - Fighter Jet - Free](https://sketchfab.com/3d-models/dassault-mirage-2000-fighter-jet-free-aca93654c4684c5282e723c5b2999f67)
by [bohmerang](https://sketchfab.com/bohmerang). The adapted model retains
the original [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
license (**noncommercial, share alike**). The converter aligns the airframe,
fits the pilot and rigs the canopy, elevons, rudder, landing gear and
lights. It leaves the download unchanged.

`models/local/mirage_stores.glb` holds its own weapons: the SAMP Type 25
bomb, the MICA, the Magic 2 and the pylon of the centreline. To rebuild it
from both downloads, in this order:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_mirage_stores.py -- \
  "$HOME/Downloads/mirage_2000-5f_with_samp_type_25.glb" \
  "$HOME/Downloads/dassault_mirage-5f.glb"
godot --headless --import
godot --headless -s tests/mirage_loadout.gd
```

Sources: the bomb and the pylon from [Mirage 2000-5F with SAMP type 25](https://sketchfab.com/3d-models/mirage-2000-5f-with-samp-type-25-02586a14267a4ddb9bf3e16cb5a7239c)
by [Jeyhun1985](https://sketchfab.com/Jeyhun1985),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); both missiles from
[Dassault Mirage-5F](https://sketchfab.com/3d-models/dassault-mirage-5f-3327b63338eb4a93bd5892d565f5f5b3)
by [OUTPISTON](https://sketchfab.com/outpiston),
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The combined file keeps the second license (**noncommercial, share alike**).
The converter takes one of each, levels it, puts it on its own axis and
leaves both downloads unchanged. GBU, JDAM, AGM-65 and the targeting pod come
from the packs the other jets use.

## Local Eurofighter Typhoon

The bundled `models/local/typhoon.glb` has four fixed rails under each wing.
The hangar adds the stores separately. To rebuild from the original download,
run from the project root:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_typhoon.py -- \
  "$HOME/Downloads/eurofighter_typhoon_-_fighter_jet_-_free.glb"
godot --headless --import
godot --headless -s tests/typhoon_model.gd
```

Source: [Eurofighter Typhoon - Fighter Jet - Free](https://sketchfab.com/3d-models/eurofighter-typhoon-fighter-jet-free-992bcc8987964ca09d55410330aa8579)
by [bohmerang](https://sketchfab.com/bohmerang). The adapted model retains
the original [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
license (**noncommercial, share alike**). The converter aligns the airframe,
copies a matching rail into the gap on each wing, fits the pilot and rigs the
canopy, canards, elevons, rudder, dorsal brake and landing gear. It leaves
the download unchanged.

## Local Saab JAS 39 Gripen

The bundled `models/local/gripen.glb` includes the original fixed pylons.
To rebuild it from the download, run from the project root:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_gripen.py -- \
  "$HOME/Downloads/saab_jas_39_gripen_-_fighter_jet_-_free.glb"
godot --headless --import
godot --headless -s tests/gripen_model.gd
```

Source: [Saab JAS 39 Gripen - Fighter Jet - Free](https://sketchfab.com/3d-models/saab-jas-39-gripen-fighter-jet-free-03d4f4f0f7e94f469299ba7db4c707c4)
by [bohmerang](https://sketchfab.com/bohmerang). The original GLB credits
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
(**noncommercial, share alike**). The adapted model retains this license.
The converter aligns the airframe, separates the canopy from the fixed
windscreen, adjusts HUD transparency, fits the crew and rigs the doors,
struts, wheels and landing lights. It leaves the download unchanged.

## Local F-35 Lightning II

Install the single-seat F-35 from the original eight-part GLB. From the
project root, run:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_lightning.py -- \
  "$HOME/Downloads/f-35_lightning_ii_-_fighter_jet_-_free.glb"
godot --headless --import
BAY_REQUIRE_LIGHTNING=1 godot --headless -s tests/lightning_model.gd
```

Press **Tab** and select **F-35**. The aircraft flies clean as supplied.
The converter writes `models/local/lightning.glb` and leaves
the download untouched.

Source: [F-35 Lightning II - Fighter Jet - Free](https://sketchfab.com/3d-models/f-35-lightning-ii-fighter-jet-free-b1ab1c0090e34b0fbfe667e706023e6d)
by [bohmerang](https://sketchfab.com/bohmerang),
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The converter aligns and rescales the model, rigs the forward-opening
canopy, landing light and gear, levels the tires and adds the bundled pilot.

## Local F-22 Raptor

Install the single-seat F-22 from the original eight-part GLB. From the
project root, run:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_raptor.py -- \
  "$HOME/Downloads/f-22_raptor_-_fighter_jet_-_free.glb"
godot --headless --import
BAY_REQUIRE_RAPTOR=1 godot --headless -s tests/raptor_model.gd
```

Press **Tab** and select **F-22**. The Raptor flies clean, with no
external stores or weapon pack required.

Source: [F-22 Raptor - Fighter Jet - Free](https://sketchfab.com/3d-models/f-22-raptor-fighter-jet-free-508de5c48845456bb033fb267ebe1d1e)
by [bohmerang](https://sketchfab.com/bohmerang),
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The converter rescales and aligns the airframe, separates the canopy
and its frame, rigs the landing gear and lights, and adds the bundled
pilot. It writes `models/local/raptor.glb` and leaves the
download unchanged.

## Local A-10 Thunderbolt II

Install the single-seat A-10 from the original eight-part GLB. From the
project root:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_warthog.py -- \
  "$HOME/Downloads/a-10_thunderbolt_ii_-_free.glb"
godot --headless --import
BAY_REQUIRE_WARTHOG=1 godot --headless -s tests/warthog_model.gd
```

Press **Tab** and select **A-10**. The aircraft flies clean unless you
install the [A-10 weapon collection](#a-10-weapon-collection) below.

Source: [A-10 Thunderbolt II - Free](https://sketchfab.com/3d-models/a-10-thunderbolt-ii-free-f297968397534b59bd41fe989497ffcb)
by [bohmerang](https://sketchfab.com/bohmerang),
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The converter rescales and aligns the airframe, separates the hinged
canopy and landing gear, and adds the bundled pilot. It writes
`models/local/warthog.glb` and leaves the download unchanged.

### A-10 weapon collection

The A-10 uses its own collection, not the US pack. Copy the original GLB
into the model directory, then import it from the project root:

```sh
cp -n "$HOME/Downloads/missile__bomb_collection_-_fighter_jets_-_free.glb" models/local/warthog_collection.glb
godot --headless --import
godot --headless -s tests/warthog_loadout.gd
```

Press **5** for Loadout. Select any pylon, then pick a store or **Empty**.
Only pylons 1 and 11 take AIM-9 pairs, and they take no other stores.
The default fits four standard AIM-9s on the two
outer twin rails, two AGM-65s, two GBU-12s and five JDAMs. Press **0** to
clear all pylons or **D** to restore the 13 default stores.

Source: [Missile & Bomb Collection - Fighter Jets - Free](https://sketchfab.com/3d-models/missile-bomb-collection-fighter-jets-free-d203b678424a43568703bf85ba680f47)
by [bohmerang](https://sketchfab.com/bohmerang),
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

## Local Su-15TM

Install the single-seat Su-15TM **with its original missiles and gun pods**.
No weapon pack is needed. From the project root:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_flagon.py -- \
  "$HOME/Downloads/sukhoi_su-15tm.glb"
godot --headless --import
BAY_REQUIRE_FLAGON=1 godot --headless -s tests/flagon_model.gd
```

Press **Tab**, select **Su-15TM**, then press **5** for Loadout.
Toggle the two wing missiles with **Q** and the two belly gun pods with
**W**, or press **0** for Clean. The mounting hardware stays on the jet.

Source: [Sukhoi Su-15TM](https://sketchfab.com/3d-models/sukhoi-su-15tm-3403b6f0f47d428eb2dd098f864d9ae1)
by [Tim Samedov](https://sketchfab.com/citizensnip),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The converter rescales and aligns the original, separates the two store
pairs, rigs the canopy and gear, and adds closed bay covers and the
bundled pilot. It writes `models/local/flagon.glb` and leaves
the download unchanged.

## Local Tomcat

Install the F-14 from the project root using the original 65-part GLB:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_tomcat.py -- \
  "$HOME/Downloads/grumman_f-14_tomcat_fighter_jet.glb"
godot --headless --import
BAY_REQUIRE_TOMCAT=1 godot --headless -s tests/tomcat.gd
```

Press **Tab**, select **F-14**, then press **5** for the
[optional missiles and tanks](../flight/director/README.md#hangar-07).
The Tomcat uses the shared flight model.

Source: [Grumman F-14 Tomcat Fighter Jet](https://sketchfab.com/3d-models/grumman-f-14-tomcat-fighter-jet-ea556e61aebf4153b9b34cdb3a64b559)
by [Muhamad Mirza Arrafi](https://sketchfab.com/MirzaArrafiERV_45),
credited in the GLB under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The importer centres and rotates the model, separates the canopy, landing
gear and equipment, and adds the bundled crew. It leaves the original
untouched and writes `models/local/tomcat.glb`.

## Local Strike Eagle

Install the F-15E as a separate aircraft from the F-15EX. From the project root:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_strike.py -- \
  "$HOME/Downloads/mcdonnell_douglas_f-15_eagle_fighter_jet.glb"
godot --headless --import
BAY_REQUIRE_STRIKE=1 godot --headless -s tests/strike.gd
BAY_REQUIRE_LOADOUT=1 godot --headless -s tests/loadout.gd
```

Press **Tab**, then click **F-15E**.
Press **5** to open [Loadout](../flight/director/README.md#hangar-07).
If the button is missing on an older export, rerun the conversion and import above.
The two Eagles share the same scale, flight model and first-person view,
but have different exterior models, cockpit artwork and paint maps.

Source: [McDonnell Douglas F-15 Eagle Fighter Jet](https://sketchfab.com/3d-models/mcdonnell-douglas-f-15-eagle-fighter-jet-703a300c4e0546429a9f9038b3344a5d)
by [Muhamad Mirza Arrafi](https://sketchfab.com/MirzaArrafiERV_45),
credited in the GLB under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The converter centres and scales the model, separates the optional artwork
and animated gear, and adds the bundled crew. It leaves the
source untouched and writes `models/local/strike.glb`.

## Local Eagle II

Install the F-15EX independently of the Super Hornet. From the project root:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_eagle.py -- \
  "$HOME/Downloads/f-15ex_eagle_ii_with_aim-9m_and_aim-120c.glb"
godot --headless --import
BAY_REQUIRE_EAGLE=1 godot --headless -s tests/eagle.gd
```

Open the hangar with **Tab** and click **F-15EX**. The Eagle is about 19.4
game metres long. It shares the arcade flight model and first-person cockpit
with the other aircraft.

With the [F-15E](#local-strike-eagle) installed, the F-15EX automatically
uses its wheels, struts and doors in the hangar and in flight. No reconversion
is needed. Without the F-15E, the F-15EX uses its bundled fallback gear.

Source: [F-15EX Eagle II](https://sketchfab.com/3d-models/f-15ex-eagle-ii-with-aim-9m-and-aim-120c-f4fdc58333bd4fddbc8dcf999005d750)
by [Jeyhun1985](https://sketchfab.com/Jeyhun1985), credited in the GLB
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The converter aligns and batches the clean exterior, retains the cockpit and
textures, and adds the bundled animated crew and landing gear. It writes
`models/local/eagle.glb` and leaves the original unchanged.

### Original Eagle II pylons

With the F-15EX and [US pack](#local-us-weapon-pack) installed, extract the
two wing pylons and their four side rails from the same Eagle II download:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_eagle_pylons.py -- \
  "$HOME/Downloads/f-15ex_eagle_ii_with_aim-9m_and_aim-120c.glb"
godot --headless --import
BAY_REQUIRE_EAGLE_PYLONS=1 godot --headless -s tests/us_wings.gd
```

The optional `models/local/eagle_pylons.glb` keeps the original materials
but excludes the tanks and missiles. Each wing shares one pylon across
all three loadout choices. Clearing the last pair also removes the pylons.
Without this file, the F-15EX uses the generic mounts.

## Local Super Hornet

Install the optional F/A-18F alongside either F-16. From the project root:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  "$HOME/Downloads/boeing-fa-18f-super-hornet-free/source/F-18.blend" \
  --python-exit-code 1 -P models/import_hornet.py
godot --headless --import
BAY_REQUIRE_HORNET=1 godot --headless -s tests/hornet.gd
```

Press **Tab**, then **← / →** or click the aircraft name. The converters
apply the same scale: the imported F/A-18F is about 18.3 game metres long
and the imported F-16 about 15.1. The flight model and first-person view
are shared. The downloaded originals are not modified. Converted files
stay under `models/local/`.

### Original Hornet pylons

With the [US pack](#local-us-weapon-pack) installed, run this once to use the
artist’s underwing pylons in place of the generic mounts:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  "$HOME/Downloads/boeing-fa-18f-super-hornet-free/source/F-18.blend" \
  --python-exit-code 1 -P models/import_hornet_pylons.py
godot --headless --import
BAY_REQUIRE_HORNET_PYLONS=1 godot --headless -s tests/us_wings.gd
```

This creates only `models/local/hornet_pylons.glb`. The middle and inner
mounts reuse the Hornet's paint maps. The source includes just the left
inner pylon, so the converter mirrors it for the right wing.

## Local Kurnass

Press **Tab**, select **F-4E**, then open **5 · Loadout** in the hangar.
The bundled F-4E includes the original GBU-15 pair, a GBU-24 pair and
AGM-62A Walleye I pairs on the inner and outer pylons. These are visual
options. No additional downloads are needed to play.

To rebuild `models/local/kurnass.glb`, run from the project root with the
four original files in this order. The converter leaves them unchanged.

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_kurnass.py -- \
  "$HOME/Downloads/f-4e_kurnass_with_gbu-15.glb" \
  "$HOME/Downloads/gbu-24_paveway_iii_lgb.glb" \
  "$HOME/Downloads/f-4_phantom_ii_-_fighter_jet_-_free.glb" \
  "$HOME/Downloads/f-4e_kurnass_with_agm-62a_walleye_i.glb"
godot --headless --import
BAY_REQUIRE_KURNASS=1 godot --headless -s tests/kurnass_model.gd
```

Sources credited in the GLBs:

- [Jeyhun1985](https://sketchfab.com/Jeyhun1985), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/):
  [F-4E Kurnass with GBU-15](https://sketchfab.com/3d-models/f-4e-kurnass-with-gbu-15-f083cf5f4d7b434c90f36d3ea9ae8bb9)
  supplies the airframe, closed gear covers and original stores. The converter
  separates both canopies and adds the bundled crew. It pairs the
  [GBU-24 Paveway III LGB](https://sketchfab.com/3d-models/gbu-24-paveway-iii-lgb-37a8bfd4ac6346ecb54690c6cabbcdc9)
  and takes only the outer pylons and four stores from
  [F-4E Kurnass with AGM-62A Walleye I](https://sketchfab.com/3d-models/f-4e-kurnass-with-agm-62a-walleye-i-1d523217d9a94884a1bab4d50995f361).
- [bohmerang](https://sketchfab.com/bohmerang), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
  (**noncommercial, share alike**): neither Kurnass includes deployed wheels.
  The converter fits the struts, wheels, doors and lamps from
  [F-4 Phantom II - Fighter Jet - Free](https://sketchfab.com/3d-models/f-4-phantom-ii-fighter-jet-free-f0b9ac8bdab149f3b75352a9f4f4e1c8).
  The adapted landing gear retains this license.

## Local F-16C Barak II

Install the Barak II alongside the Fighting Falcon. From the project root,
convert the original 51-part GLB and import it into Godot:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_barak.py -- \
  "$HOME/Downloads/f-16c_barak_ii.glb"
godot --headless --import
BAY_REQUIRE_BARAK=1 godot --headless -s tests/barak_model.gd
```

Press **Tab**, select **Barak II**, then press **5** for
[Loadout](../flight/director/README.md#hangar-07). The AIM-9s, AIM-120s,
wing tanks and centre tank come from this GLB. When the local Fighting
Falcon is installed, the Barak uses its struts, wheels, doors and landing
lights. Otherwise it keeps the bundled gear. No weapon pack is required.

Source: [F-16C Barak II](https://sketchfab.com/3d-models/f-16c-barak-ii-254d71878cd24eb0915c0bb04147bcba)
by [Jeyhun1985](https://sketchfab.com/Jeyhun1985), credited in the GLB under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The converter
aligns the aircraft, separates the canopy and stores, and adds the bundled
crew and landing gear. It writes `models/local/barak.glb` and
leaves the original unchanged.

## Local Fighting Falcon

The flight and hangar scenes prefer `models/local/falcon.glb` when installed.
Choose **Fighting Falcon** in the aircraft paint setting to see the source
finish. The other three paints use the same local airframe.

To install from the **f-16-fighting-falcon-fighter-jet-free** download, run
from the project root (tested with Blender 5.3 and Godot 4.8):

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  "$HOME/Downloads/f-16-fighting-falcon-fighter-jet-free/source/F-16.blend" \
  --python-exit-code 1 -P models/import_falcon.py
godot --headless --import
BAY_REQUIRE_FALCON=1 godot --headless -s tests/local_falcon.gd
```

The converter expects this file's mesh names and packed maps. It adds
the bundled pilot and helmet, separates the animated landing gear and
leaves the downloaded file untouched. To restore Pacific Haze, move
`models/local/` outside the project and restart Godot.

Only extracted texture copies are ignored by Git. Check the
source asset's distribution terms before shipping a game export containing it.

### Block 52 pylons and fuel tanks

With the local F-16 and [US pack](#local-us-weapon-pack) installed, run:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_blk52_pylons.py -- \
  "$HOME/Downloads/f-16c_blk_52_sead_loadout.glb"
godot --headless --import
BAY_REQUIRE_BLK52_PYLONS=1 godot --headless -s tests/us_wings.gd
BAY_REQUIRE_US=1 godot --headless -s tests/us_loadout.gd
```

The converter aligns all six underwing pylons as a group, preserving the
donor's spacing, rails and two 370-gallon tanks. It keeps their materials
in `models/local/falcon_blk52_pylons.glb` without replacing the aircraft.
This file takes priority over the original Falcon pylons below. Re-run
the converter if the loadout still shows tanks as the only inner choice.
The current export separates each tank from its pylon so the same pylon
can also carry a GBU-24, AGM-88 or AGM-65. **K** toggles the tank pair.

To add the two optional intake pods from the same donor, run:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P models/import_blk52_pods.py -- \
  "$HOME/Downloads/f-16c_blk_52_sead_loadout.glb"
godot --headless --import
BAY_REQUIRE_BLK52_PODS=1 godot --headless -s tests/us_wings.gd
```

This exports the ASQ-213 and Sniper with their original mounts and optics to
`models/local/falcon_blk52_pods.glb`, aligned to the local Falcon intake.
In **5 → Loadout**, use **N** and **M** independently. Without this file the
four wing columns remain available and saved pod choices are retained until cleared.

Source: [F-16C BLK 52 SEAD Loadout](https://sketchfab.com/3d-models/f-16c-blk-52-sead-loadout-f0092ec4cb05448eafa5d7d8a27f5c78)
by [billsnavycareer](https://sketchfab.com/billsnavycareer), credited in the
download under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

### Original Falcon pylons

The Block 52 export takes precedence. To test the original mounts below,
move the Block 52 GLB outside the project before importing.

For the downloaded F-16 with the [US pack](#local-us-weapon-pack), extract
the four underwing mounts from the same Blender file:

```sh
blender -b --factory-startup --offline-mode --disable-autoexec \
  "$HOME/Downloads/f-16-fighting-falcon-fighter-jet-free/source/F-16.blend" \
  --python-exit-code 1 -P models/import_falcon_pylons.py
godot --headless --import
BAY_REQUIRE_FALCON_PYLONS=1 godot --headless -s tests/us_wings.gd
```

The optional `models/local/falcon_pylons.glb` uses the Falcon's paint maps.
Without either pylon file, the downloaded F-16 keeps its generic mounts.
The bundled Pacific Haze model always uses its own mounting positions.

## Pacific Haze

Without the local model Godot loads [jet.glb](jet.glb). Open [Pacific-Haze.blend](source/Pacific-Haze.blend)
in Blender for the editable, gear-down model with packed textures. The source
folder is excluded from Godot import so it doesn't load a second aircraft.

[In flight over the Golden Gate](../docs/pacific-haze.png) ·
[Studio view with gear down](../docs/pacific-studio.png)

The Blender file is a snapshot. Rebuilding the GLB runs the Python generator,
not the snapshot. Make repeatable geometry edits in `build.py` and
`jet_art/details.py`; keep the object names and pivot origins if editing by hand.

## Rebuild

The files were generated with Blender MCP's `execute_blender_code` tool in
an isolated Blender 5.3 process, using local stdio instead of a network listener.
The GLBs are ready for Godot; Blender is only needed to edit and rebuild them.
From the repository root, regenerate both directly with:

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/build.py
```

Append `-- jet` to rebuild only the aircraft. Its panel lines, fasteners, wear
and markings are drawn in `models/jet_art/skin.py` with Blender's bundled NumPy.
The 4096² color, roughness and tangent-space normal maps are embedded in
`jet.glb`; no external images or fonts are needed. The fin has a separate
UV island on each side so the fleet number reads left to right from either
side. A fourth UV island holds the underside and intake. Scratches are
clustered near access panels; a separate height field makes seams appear
deeper than the painted markings.

## Animation in Godot

The GLB opens in a neutral, gear-down pose. In flight, [trim.gd](../flight/airframe/trim.gd)
groups the parts around their Blender origins:

- The helmet turns relative to the pilot, who reclines with the seat. Outer wings flex with their tabs
  and tip lights, retaining the hull's paint coordinates.
- Each door opens before its leg extends. The tire spins independently as
  the strut shortens on pavement; only the visual shell settles.
- The canopy projects reflected views onto the bay imagery and two moving
  cloud layers. The paint samples the same cloud shadows as the landscape.
- On every jet, the exhaust petals narrow as throttle rises toward 70%,
  then open for full thrust. The plume follows the opening. The pose depends
  only on throttle, so replay seeks need no extra animation state.

The default Pacific Haze finish and three alternate schemes (Sunset Relay,
Blue Comet and Sea Glass) share one set of maps. `effects.set_livery(index)`
changes the finish without loading a new model. The aircraft's arcade
attitude poses the separate meshes; they do not affect gameplay. See the
[cockpit guide](../flight/cockpit/README.md) for interior artwork.

After importing, run `godot --headless -s tests/airframe.gd` for the tanks,
gear travel and runway contact, `godot --headless -s tests/finish.gd`
for maps and liveries, and `godot --headless -s tests/rig.gd` for motion
and weather bindings. Run `godot --headless -s tests/nozzle.gd` to check
the bundled jet and all installed local exhausts.

Units are metres, Godot +Y up, -Z forward. The jet's aft glow is centered at
`(0, -0.04, 6.99)`. The bridge origin is at sea level halfway between the two
towers, with local -Z toward Marin and +Z toward San Francisco.

## Carrier and deck kit

The carrier at sea uses the local **USS Enterprise** when installed. Otherwise
it uses the bundled CV 72. Both have independently rigged lifts and a blast
deflector. Both park the same F/A-18F used in flight on deck and on the
elevators, with folded wings, empty seats and landing gear down. If the
local Hornet is missing or incompatible, the bundled deck jet takes its
place. The tow tractors and crew are bundled with the game.

To fit the local model, put the original `uss_enterprise_cvn-65_aircraft_carrier.glb`
in your Downloads folder. From the project root run:

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/import_enterprise.py
godot --headless --import
```

The importer checks the exact source before splitting its material batches.
It scales and orients the ship, separates the two starboard lifts and launch
deflector, and clears equipment from the moving platforms. The original
download stays untouched. The result is saved in `models/local/enterprise.glb`.
Source: [USS Enterprise CVN-65 Aircraft Carrier](https://sketchfab.com/3d-models/uss-enterprise-cvn-65-aircraft-carrier-f1b46fa2de8f409cbbe693f7f10dc3b8)
by Muhamad Mirza Arrafi, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The bundled art was generated via Blender MCP. To rebuild the GLBs and
compressed Blender snapshots from the project root:

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/carrier.py
blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/deck_kit.py
godot --headless --import
```

## Local US weapon pack

Install the optional [US Weapon Pack](https://sketchfab.com/3d-models/us-weapon-pack-c0783151b0024554a97d8ed6e5082745)
by Rhine_Lab_Muelsyse ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/))
from the project root if you need to restore the original file.

```sh
mkdir -p models/local
cp -n "$HOME/Downloads/us_weapon_pack.glb" models/local/
godot --headless --import
BAY_REQUIRE_US=1 godot --headless -s tests/us_pack.gd
```

The game reorients and scales the gallery meshes and attaches their separate
glass parts without rewriting any source model. The oversized GBU-57 is not
fitted. These are cosmetic combinations, not a compatibility simulation.

## Hangar weapons loader

The optional [Weapons Loader](https://sketchfab.com/3d-models/weapons-loader-016ca0f9b98b4ffbbe0e55f235bef496)
by Sengchor ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)) parks beside
the left wing. The hangar levels the wheels and displays the US pack's AIM-54
Phoenix on the platform without changing the aircraft loadout. Without the pack,
the platform stays empty. Both source models remain unchanged.

```sh
mkdir -p models/local
cp -n "$HOME/Downloads/weapons_loader.glb" models/local/
godot --headless --import
BAY_REQUIRE_LOADER=1 godot --headless -s tests/walkaround.gd
```
