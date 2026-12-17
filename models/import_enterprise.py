"""Fit Muhamad Mirza Arrafi's CVN-65 to the simulator. See models/README.md."""
import hashlib
import json
import struct
import tempfile
from math import pi
from pathlib import Path

import bpy
from mathutils import Matrix

SOURCE = Path.home() / "Downloads/uss_enterprise_cvn-65_aircraft_carrier.glb"
DIGEST = "645c0dac889f0f5b1be575e76b0f03d827a3694a40a7039dc230395d0af94cb7"
# Inclusive triangle runs in the artist's material batches. Split before import:
# Blender removes degenerate faces and renumbers the remaining triangles.
LIFTS = {
    "LiftForward": {2: [(12, 15)], 6: [(850, 865)], 5: [(10135, 10200)],
                    0: [(11076, 11283)], 10: [(16951, 16956)],
                    12: [(1449, 1460), (2048, 2059)]},
    "LiftAft": {2: [(4, 7)], 6: [(882, 898)], 5: [(10008, 10071)],
                0: [(10452, 10505), (10714, 10867)], 10: [(16939, 16944)],
                12: [(1425, 1436), (2024, 2035)]},
    "Deflector": {4: [(2, 853)]},
    # Clear the baked vehicles where the new air wing rides the lifts.
    "Remove": {7: [(0, 3029)], 17: [(0, 751)]},
}


def separate(raw):
    length, = struct.unpack_from("<I", raw, 12)
    doc = json.loads(raw[20:20+length])
    data = bytearray(raw[28+length:])
    groups = {"Hull": [], "LiftForward": [], "LiftAft": [], "Deflector": []}
    for i, mesh in enumerate(doc["meshes"]):
        if i in (1, 3, 8, 17):
            continue
        surface = mesh["primitives"][0]
        if i not in (0, 2, 4, 5, 6, 7, 10, 12):
            groups["Hull"].append(surface)
            continue
        accessor = doc["accessors"][surface["indices"]]
        view = doc["bufferViews"][accessor["bufferView"]]
        offset = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        assert accessor["componentType"] == 5125
        target = ["Hull"] * (accessor["count"] // 3)
        for group, runs in LIFTS.items():
            for first, last in runs.get(i, []):
                target[first:last+1] = [group] * (last-first+1)
        for name in groups:
            packet = b"".join(raw[28+length+offset+12*j:28+length+offset+12*j+12]
                              for j, label in enumerate(target) if label == name)
            if not packet:
                continue
            groups[name].append(dict(surface, indices=len(doc["accessors"])))
            doc["accessors"].append(dict(accessor, bufferView=len(doc["bufferViews"]),
                                         byteOffset=0, count=len(packet)//4))
            doc["bufferViews"].append(dict(buffer=0, byteLength=len(packet), byteOffset=len(data)))
            data.extend(packet)
    doc["meshes"] = []
    doc["nodes"] = []
    # glTF coordinates: raw -X bow, -Y up, +Z starboard.
    for name, primitives in groups.items():
        if primitives:
            doc["nodes"].append(dict(name=name, mesh=len(doc["meshes"])))
            doc["meshes"].append(dict(name=name, primitives=primitives))
    doc["scenes"] = [{"nodes": list(range(len(doc["nodes"])))}]
    doc["buffers"][0]["byteLength"] = len(data)
    text = json.dumps(doc).encode()
    text += b" " * (-len(text) % 4)
    header = struct.pack("<4sIII4s", b"glTF", 2, 28+len(text)+len(data), len(text), b"JSON")
    return header + text + struct.pack("<I4s", len(data), b"BIN\0") + data


def build():
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError("Run in a fresh background session")
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("This rig requires the original CVN-65 export")
    bpy.ops.wm.read_homefile(use_empty=True)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "rig.glb"
        path.write_bytes(separate(raw))
        bpy.ops.import_scene.gltf(filepath=str(path))
    # In Blender coordinates, x' = -y, y' = -x, z' = -z.
    scale = .695
    align = Matrix(((0, -scale, 0, 0), (-scale, 0, 0, 6*scale),
                    (0, 0, -scale, 20-46.28*scale), (0, 0, 0, 1)))
    pivots = {"LiftForward": (26.9, 33.3, 20), "LiftAft": (27.4, -77.2, 20),
              "Deflector": (11.88, 58.7, 20)}
    for obj in bpy.context.scene.objects:
        obj.location = pivots.get(obj.name, (0, 0, 0))
        obj.data.transform(Matrix.Translation(-obj.location) @ align)
    # Keep the actuator wells below the hinged steel leaves. The original
    # panels are thin, with six independent rams beneath the flight deck.
    import bmesh
    flap = bpy.data.objects["Deflector"]
    bed = flap.copy()
    bed.data = flap.data.copy()
    bed.name = "Well"
    bpy.context.collection.objects.link(bed)
    for obj in [bed, flap]:
        mesh = bmesh.new()
        mesh.from_mesh(obj.data)
        removed = [f for f in mesh.faces if (min(v.co.z for v in f.verts) < -.23) == (obj == flap)]
        bmesh.ops.delete(mesh, geom=removed, context='FACES')
        mesh.to_mesh(obj.data)
        mesh.free()
        print(obj.name, len(obj.data.polygons))
    out = Path("models/local")
    out.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out/"enterprise.glb"), export_format="GLB",
                              export_copyright="USS Enterprise CVN-65 by Muhamad Mirza Arrafi, CC BY 4.0; modified")


build()
