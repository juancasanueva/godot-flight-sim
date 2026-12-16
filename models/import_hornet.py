"""Install the local F-18.blend in the same game units as the Falcon."""
from pathlib import Path
import sys

from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS, export_aircraft

# Both artists' files use tenths of a game metre. Center along the
# fuselage and seat the main wheels on the studio floor at -2.
ALIGN = Matrix(((0, -.1, 0, 0), (.1, 0, 0, -2.56),
                (0, 0, .1, .426), (0, 0, 0, 1)))


def gear_part(group):
    # Blender coordinates: X across the aircraft, Y forward, Z up.
    x, y, z = zip(*(v.co for v in group))
    cx = (min(x) + max(x)) / 2
    if min(y) > 0:
        # Lower the tires together, blending into the fixed upper strut.
        drop = .135
        for v in group:
            v.co.z -= drop * max(0, min(1, (-v.co.z - .5) / .8))
        if min(z) < -1.84:
            return "NoseWheel", Vector((0, (min(y) + max(y)) / 2, (min(z) + max(z)) / 2 - drop))
        if abs(cx) > .14 or max(y) - min(y) > 1:
            return "NoseDoor", Vector((.16, 3.8, -.2))
        return "NoseGear", Vector((0, 3.7, -.1))
    side = 1 if cx > 0 else -1
    label = "Starboard" if side > 0 else "Port"
    if min(z) < -1.95 or min(abs(v) for v in x) > 1.46:
        return label + "Wheel", Vector((side * 1.60, -1.945, -1.605))
    if max(y) - min(y) > .9 or min(z) > -.62:
        return label + "Door", Vector((side * .33, -1.55, -.42))
    return label + "Gear", Vector((side * .72, -1.55, -.18))


if __name__ == "__main__":
    export_aircraft("F18-", "Hornet", ALIGN, MODELS / "local" / "hornet.glb",
                    gear_part, [(.14, .675), (-1.36, .75)])
