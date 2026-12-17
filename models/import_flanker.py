"""Install the local SU-35.blend without saving changes to the source scene."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS, export_aircraft

# Turn the artist's +X nose toward +Y (Godot -Z), centre the fuselage
# and place the main tires on the hangar floor at -2 metres.
ALIGN = Matrix(((0, -.1, 0, 0), (.1, 0, 0, -2.8732),
                (0, 0, .1, .4331), (0, 0, 0, 1)))


def gear_part(group):
    x, y, z = zip(*(v.co for v in group))
    cx = (min(x) + max(x)) / 2
    if min(y) > 0:
        # Extend the short nose oleo without moving the upper attachment.
        for v in group:
            v.co.z -= .398 * max(0, min(1, (-v.co.z - .2) / .8))
        if min(z) < -1.59:
            return "NoseWheel", Vector((0, 2.933, -1.699))
        if abs(cx) > .22 or max(y) - min(y) > .7:
            return "NoseDoor", Vector((.29, 3.8, .58))
        return "NoseGear", Vector((0, 3.2, .52))

    side = 1 if cx > 0 else -1
    label = "Starboard" if side > 0 else "Port"
    if min(z) < -1.7:
        return label + "Wheel", Vector((side * 2.178, -2.775, -1.531))
    if (min(z) > 0 and abs(cx) > 1.9) or max(y) - min(y) > 1:
        return label + "Door", Vector((side * 1.99, -1.9, .75))
    return label + "Gear", Vector((side * 1.8, -2.94, .49))


if __name__ == "__main__":
    bpy.context.scene.objects["SU-35canopy"].name = "SU-35-canopy"
    output = MODELS / "local" / "flanker.glb"
    output.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as folder:
        staged = Path(folder) / output.name
        export_aircraft("SU-35-", "Flanker", ALIGN, staged, gear_part, [(1.86, 1.14)])
        staged.replace(output)
