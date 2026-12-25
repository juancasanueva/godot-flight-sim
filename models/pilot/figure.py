"""The person: a scan sat down in the seat of a jet. Pilot space is +Y ahead, +Z up, the chest at the origin."""
from math import radians

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

import crew

NECK = Vector((0, .03, .243)) # Where the helmet turns, given by the aircraft exports.
SIZE = .93 # The canopies of the models leave little room above a helmet.
SINK = .035 # For the same reason the helmet turns a little above the real joint.
LEAN = radians(4) # On top of that of the recorded sitter.


def bone(skeleton, name):
    return skeleton.pose.bones['Bip01 '+name]


def turn(skeleton, name, by):
    """Rotate a bone and all that hangs on it, about its head, in the space of the skeleton."""
    b = bone(skeleton, name)
    at = Matrix.Translation(b.head)
    b.matrix = at@by.to_matrix().to_4x4()@at.inverted()@b.matrix
    bpy.context.view_layer.update()


def aim(skeleton, name, tip, target):
    """Swing a bone so that the joint `tip` further down points at the target."""
    b = bone(skeleton, name)
    now = (bone(skeleton, tip).head-b.head).normalized()
    turn(skeleton, name, now.rotation_difference((target-b.head).normalized()))


def reach(skeleton, upper, lower, end, target, pole):
    """Two bones to a target, with the joint between them on the side of `pole`."""
    a, b, c = (bone(skeleton, n).head.copy() for n in (upper, lower, end))
    long, short = (b-a).length, (c-b).length
    way = target-a
    far = min(way.length, (long+short)*.999)
    way.normalize()
    along = (long**2-short**2+far**2)/(2*far)
    side = (pole-way*pole.dot(way)).normalized()
    joint = a+way*along+side*max(long**2-along**2, 0)**.5
    aim(skeleton, upper, lower, joint)
    aim(skeleton, lower, end, a+way*far)


def load(scan):
    """Body and head of a scan as separate meshes on one skeleton, in metres, facing -Y."""
    skeleton, body, slots = crew.person(scan)
    crew.settle_bones(skeleton, body)
    return skeleton, body, slots


def rest_frame(skeleton, clip, frame):
    """Take one moment of a recorded movement."""
    look = dict(clip=clip, cut=(frame, frame+60))
    crew.motion(skeleton, look, False)
    bpy.context.scene.frame_set(0)
    matrices = {b.name: b.matrix_basis.copy() for b in skeleton.pose.bones}
    skeleton.animation_data_clear()
    for b in skeleton.pose.bones:
        b.matrix_basis = matrices[b.name]
    bpy.context.view_layer.update()


def to_seat(skeleton):
    """Transform from the space of the scan to pilot space."""
    turned = Matrix.Rotation(LEAN, 4, 'X')@Matrix.Rotation(radians(180), 4, 'Z')@Matrix.Scale(SIZE, 4)
    neck = turned@bone(skeleton, 'Neck').head
    return Matrix.Translation(NECK-Vector((0, 0, SINK))-neck)@turned


# Wrists and ankles in pilot space with the side their elbows and knees point to, for the right (+X);
# the left mirrors them unless given. Grip: where the fingers point, where the palm looks, how far they curl.
SEATED = {'Hand': ((.168, .292, -.150), (.35, -.55, -1)), 'L Hand': ((-.172, .282, -.132), (-.38, -.5, -1)),
    'Foot': ((.140, .645, -.610), (.10, .3, 1)), 'Grip': ((-.22, .90, -.36), (-.20, -.30, -.93), 34),
    'L Grip': ((.16, .93, -.33), (.14, -.30, -.94), 27)}
# Under the parachute: the hands hold the risers, the legs hang a little bent.
HANGING = {'Hand': ((.196, .035, .485), (.8, .55, -.25)), 'L Hand': ((-.200, .040, .470), (-.8, .60, -.25)),
    'Foot': ((.105, .110, -1.010), (.12, 1, .1)), 'L Foot': ((-.125, .175, -.985), (-.12, 1, .1)), 'Grip': ((-.12, .10, 1), (-.75, .60, 0), 62)}
LIMBS = {'Hand': ('UpperArm', 'Forearm'), 'Foot': ('Thigh', 'Calf')}


def aside(targets, side, key):
    """A target for one side: its own, or that of the other side mirrored."""
    s = 1 if side == 'R ' else -1
    if side+key in targets:
        return targets[side+key]
    return [(s*v[0], *v[1:]) if isinstance(v, tuple) else v for v in targets[key]]


def pose(skeleton, targets):
    """Bend arms and legs until hands and feet are where the pose wants them."""
    back = to_seat(skeleton).inverted()
    way = back.to_3x3()
    for side in ('R ', 'L '):
        for end, (upper, lower) in LIMBS.items():
            spot, pole = aside(targets, side, end)
            reach(skeleton, side+upper, side+lower, side+end, back@Vector(spot), way@Vector(pole))
        grip(skeleton, side, *aside(targets, side, 'Grip'), way)


def grip(skeleton, side, along, palm, curl, way):
    """Turn a hand and close its fingers around whatever it rests on."""
    def axes():
        hand, first, second, last = (bone(skeleton, side+n).head for n in ('Hand', 'Finger1', 'Finger2', 'Finger4'))
        x = (second-hand).normalized()
        across = first-last
        z = x.cross(across).normalized()
        thumb = bone(skeleton, side+'Finger0').head-hand
        across = z.cross(x)
        return x, across, z if thumb.dot(z) > 0 else -z
    x, across, z = axes()
    goal = (way@Vector(along)).normalized()
    look = way@Vector(palm)
    look = (look-goal*look.dot(goal)).normalized()
    now = Matrix((x, z.cross(x), z)).transposed()
    then = Matrix((goal, look.cross(goal), look)).transposed()
    turn(skeleton, side+'Hand', (then@now.inverted()).to_quaternion())
    x, across, z = axes()
    hinge = x.cross(z).normalized() # From the direction of the fingers towards the palm.
    for finger in range(1, 5):
        for joint, share in (('', 1), ('1', 1.15), ('2', .7)):
            turn(skeleton, f'{side}Finger{finger}{joint}', Quaternion(hinge, radians(curl*share*(1+.10*(finger-2)))))
    for joint in ('1', '2'):
        turn(skeleton, f'{side}Finger0{joint}', Quaternion(hinge, radians(curl*.4)))


def freeze(body, skeleton):
    """The mesh as posed, in pilot space, without its skeleton."""
    bpy.context.view_layer.update()
    to = to_seat(skeleton)
    mesh = bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()),
        preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get())
    mesh.transform(to@body.matrix_world)
    still = bpy.data.objects.new(body.name, mesh)
    for g in body.vertex_groups:
        still.vertex_groups.new(name=g.name)
    bpy.context.scene.collection.objects.link(still)
    return still


def upright(head, skeleton):
    """The head as scanned, looking straight ahead, on the pivot of the helmet."""
    turned = Matrix.Rotation(radians(180), 4, 'Z')@Matrix.Scale(SIZE, 4)
    neck = turned@skeleton.data.bones['Bip01 Neck'].head_local
    mesh = bpy.data.meshes.new_from_object(head)
    mesh.transform(Matrix.Translation(NECK-Vector((0, 0, SINK))-neck)@turned@head.matrix_world)
    return mesh


def carry(wear, seated, loose, moves, sleeves):
    """The gear moved like the cloth next to it; stiff parts keep their shape. moves: matrix per bone.

    The hands rest on the gear in the seat, so only what is sewn to the sleeves (vertices) follows the arms.
    """
    mesh = wear.data.copy()
    names = [g.name for g in seated.vertex_groups]
    order = sorted({n for n in names if n in moves})
    column = {names.index(n): order.index(n) for n in order}
    skin = np.zeros((len(seated.data.vertices), len(order)))
    for v in seated.data.vertices:
        for g in v.groups:
            if g.group in column:
                skin[v.index, column[g.group]] = g.weight
    arms = np.array([any(k in n for k in ('UpperArm', 'Forearm', 'Hand', 'Finger')) for n in order])
    skin /= np.maximum(skin.sum(1, keepdims=True), 1e-9)
    trunk = np.where(arms, 0, skin)
    trunk /= np.maximum(trunk.sum(1, keepdims=True), 1e-9)
    faces = [tuple(p.vertices) for p in seated.data.polygons]
    spots = [v.co for v in seated.data.vertices]
    share = skin[:, arms].sum(1)
    calm = [f for f in faces if share[list(f)].max() < .7]
    cloths = {True: (faces, skin, BVHTree.FromPolygons(spots, faces)), False: (calm, trunk, BVHTree.FromPolygons(spots, calm))}
    points = np.empty(len(mesh.vertices)*3, np.float32)
    mesh.vertices.foreach_get('co', points)
    points = points.reshape(-1, 3)
    weights = np.empty((len(points), len(order)))
    height = np.empty(len(points)) # Over the cloth.
    for i, p in enumerate(points):
        cloth, by, tree = cloths[i in sleeves]
        spot, normal, face, _ = tree.find_nearest(Vector(p))
        height[i] = (Vector(p)-spot).dot(normal)
        near = np.array([1/(1e-4+(spots[k]-spot).length) for k in cloth[face]])
        weights[i] = near@by[list(cloth[face])]/near.sum()
    group = np.empty(len(points), np.int32)
    mesh.attributes['group'].data.foreach_get('value', group)
    for g in np.unique(group[group > 0]):
        weights[group == g] = weights[group == g].mean(0)
    matrices = np.array([moves[n] for n in order])
    mixed = np.einsum('ij,jkl->ikl', weights, matrices)
    moved = np.einsum('ikl,il->ik', mixed, np.concatenate([points, np.ones((len(points), 1))], 1))[:, :3]
    # Soft gear does not sink into the cloth where a joint bends.
    tree = BVHTree.FromPolygons([v.co for v in loose.data.vertices], [tuple(p.vertices) for p in loose.data.polygons])
    for i in np.flatnonzero((group == 0) & (np.abs(height) < .03)):
        spot, normal, _, _ = tree.find_nearest(Vector(moved[i]))
        sunk = height[i]-(Vector(moved[i])-spot).dot(normal)
        if 0 < sunk < .06:
            moved[i] += np.array(normal)*sunk
    for g in np.unique(group[group > 0]): # Stiff parts step out as a whole.
        part = np.flatnonzero((group == g) & (np.abs(height) < .03))
        out, most = None, 0
        for i in part[::3]:
            spot, normal, _, _ = tree.find_nearest(Vector(moved[i]))
            sunk = height[i]-(Vector(moved[i])-spot).dot(normal)
            if most < sunk < .05:
                out, most = np.array(normal), sunk
        if out is not None:
            moved[group == g] += out*most
    mesh.vertices.foreach_set('co', moved.astype(np.float32).ravel())
    if 'custom_normal' in mesh.attributes: # They belong to the seated pose.
        mesh.attributes.remove(mesh.attributes['custom_normal'])
    mesh.update()
    still = bpy.data.objects.new(wear.name, mesh)
    bpy.context.scene.collection.objects.link(still)
    return still
