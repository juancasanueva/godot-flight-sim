extends Node3D
## Separate the studio model at its existing triangle seams. Never edit the
## shared GLB meshes: the flying aircraft may be using them at the same time.

# Frame pivot (Y, Z) and the raked windshield seam z + slope*y = offset.
# The F-16 exports have a continuous bubble, with no fixed front pane.
const PIVOTS := {
	"Falcon": Vector2(.776, -1.894), "Bundled": Vector2(.763, -1.610),
	"Barak": Vector2(.71, -2.64),
	"Flagon": Vector2(.79, -3.84),
	"Warthog": Vector2(1.76, -3.39),
	"Raptor": Vector2(1.27, -3.906),
	"Lightning": Vector2(.808, -6.073),
	"Widow": Vector2(1.34, -4.57),
	"Kurnass": Vector2(1.66, -4.56),
	"Typhoon": Vector2(1.34, -1.89),
	"Mirage": Vector2(.55, -2.32),
	"Rafale": Vector2(.87, -2.90),
	"Gripen": Vector2(.225, -2.72),
	"Fishbed": Vector2(.245, -2.72),
	"Felon": Vector2(1.35, -4.85),
	"Hornet": Vector2(1.424, -1.426), "Eagle": Vector2(1.248, -2.171),
	"Strike": Vector2(1.572, -2.196), "Tomcat": Vector2(1.043, -1.932),
	"Flanker": Vector2(1.888, -4.393), "Fulcrum": Vector2(1.148, -2.365)
}
const SEAMS := {
	"Hornet": Vector2(.23, -4.392), "Eagle": Vector2(.29, -5.120),
	"Strike": Vector2(.27, -5.095), "Tomcat": Vector2(.36, -5.156),
	"Flanker": Vector2(.44, -5.364), "Fulcrum": Vector2(.26, -3.60)
}

const SIDEWAYS := {"Gripen": .40, "Rafale": .43, "Fishbed": .39} # Hinged on the starboard sill, so far out.

var model: String
var rear: Node3D


func fit(jet: Node3D, trim: Node3D) -> void:
	model = trim.airframe if trim.local_body else "Bundled"
	name = "CanopyHinge"
	var hinge: Vector2 = PIVOTS[model]
	position = Vector3(SIDEWAYS.get(model, 0.0), hinge.x, hinge.y)
	jet.add_child(self)
	if model == "Bundled":
		_split(jet.get_node("jet"), [1, 4, 5])
	elif model in ["Flagon", "Warthog", "Raptor", "Felon", "Lightning", "Widow", "Kurnass", "Gripen", "Typhoon", "Mirage", "Rafale", "Fishbed"]:
		_mount(jet, trim, self, model)
		if model == "Kurnass":
			rear = Node3D.new()
			rear.name = "RearCanopyHinge"
			rear.position = Vector3(0, 1.68, -3.10)
			jet.add_child(rear)
			_mount(jet, trim, rear, "KurnassRear")
	else:
		_split(jet.get_node(model + "Canopy"), [], true)
		_split(jet.get_node(model + "Body"), [6 if model == "Strike" else 0])
		var deck := jet.get_node_or_null(model + "Deck")
		if deck:
			_split(deck, [{"Eagle":1, "Strike":6, "Tomcat":19}.get(model, 0)])


# Ground compression acts on each hinge, not its glass and frame individually.
func _mount(jet: Node3D, trim: Node3D, hinge: Node3D, prefix: String) -> void:
	trim.rest_height[hinge] = hinge.position.y
	for part in [prefix + "Canopy", prefix + "Frame"] + ([prefix + "RearGlass"] if prefix == "Rafale" else []):
		var piece := jet.get_node(part)
		trim.rest_height.erase(piece)
		piece.reparent(hinge)


func pose(travel: float) -> void:
	if SIDEWAYS.has(model):
		rotation.z = -1.20 * travel
		return
	# The Lightning opens from the forward sill, lifting its trailing edge.
	rotation.x = (-.51 if model == "Lightning" else .51) * travel
	if rear:
		rear.rotation.x = rotation.x


func _pane(p: Vector3) -> bool:
	if absf(p.x) > .65 or p.z > -1.3:
		return false
	if model == "Bundled":
		return not (absf(p.x) < .15 and p.z > -4.55 and p.z < -4.4 and p.y < .84)
	if model in ["Falcon", "Barak"]:
		return true
	if model == "Strike" and absf(p.x) < .18 and p.z < -5.42 and p.y < 1.69:
		return false # HUD
	var seam: Vector2 = SEAMS[model]
	return p.z + seam.x * p.y > seam.y


func _split(source: MeshInstance3D, surfaces: Array, glass := false) -> void:
	var body := source.name.ends_with("Body")
	var fixed := ArrayMesh.new()
	var overrides: Array[Material] = []
	var moving := ArrayMesh.new()
	for i in source.mesh.get_surface_count():
		var arrays := source.mesh.surface_get_arrays(i)
		if glass or i in surfaces:
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
			var cut := PackedInt32Array()
			var keep := PackedInt32Array()
			var start := 0
			var frame := not glass and not (model == "Bundled" and i == 5)
			var groups := _islands(points, indices, body) if frame else {}
			for j in range(0, indices.size(), 3):
				var a := indices[j]
				var b := indices[j+1]
				var c := indices[j+2]
				var lift := false
				if not frame:
					lift = _pane((points[a] + points[b] + points[c])/3)
				elif groups.has(a):
					lift = _frame(groups[a], body, points[a], points[b], points[c])
				if lift:
					if j > start:
						keep.append_array(indices.slice(start, j))
					start = j + 3
					cut.append(a)
					cut.append(b)
					cut.append(c)
			if not cut.is_empty():
				arrays[Mesh.ARRAY_INDEX] = cut
				_surface(moving, arrays, source.get_active_material(i))
				keep.append_array(indices.slice(start))
				if keep.is_empty():
					continue
				arrays[Mesh.ARRAY_INDEX] = keep
		_surface(fixed, arrays, source.mesh.surface_get_material(i))
		overrides.append(source.get_surface_override_material(i))
	if moving.get_surface_count() == 0:
		return
	var piece := MeshInstance3D.new()
	piece.name = source.name + "Moving"
	piece.mesh = moving
	piece.transform = transform.affine_inverse() * source.transform
	add_child(piece)
	if fixed.get_surface_count() == 0:
		source.hide()
	else:
		# Keep source PBR maps separate from the live livery. A surface that
		# moved in full no longer occupies a slot on the fixed mesh.
		source.mesh = fixed
		for i in fixed.get_surface_count():
			source.set_surface_override_material(i, overrides[i])


func _surface(mesh: ArrayMesh, arrays: Array, material: Material) -> void:
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(mesh.get_surface_count()-1, material)


# Find connected trim islands in the cockpit region. Join coincident UV
# seams only for the lookup; the original normals, UVs and indices survive.
func _islands(points: PackedVector3Array, indices: PackedInt32Array, body: bool) -> Dictionary:
	var weld := not body or model in ["Fulcrum", "Barak", "Eagle", "Strike", "Tomcat"]
	var roots := {}
	var links := {}
	var positions := {}
	var floor_y := .78 if model == "Eagle" else .29
	for i in points.size():
		var p := points[i]
		if absf(p.x) > .72 or p.y < floor_y or p.z < -7.5 or p.z > -1.2:
			continue
		var root := i
		if weld:
			root = positions.get_or_add(p, i)
		roots[i] = root
		links[root] = []
	for j in range(0, indices.size(), 3):
		var a: int = roots.get(indices[j], -1)
		if a < 0:
			continue
		for k in [j+1, j+2]:
			var b: int = roots.get(indices[k], -1)
			if b >= 0:
				links[a].append(b)
				links[b].append(a)
	var boxes := {}
	for start in links:
		if boxes.has(start):
			continue
		var box := AABB(points[start], Vector3.ZERO)
		var queue := [start]
		boxes[start] = box
		for a in queue:
			for b in links[a]:
				if not boxes.has(b):
					box = box.expand(points[b])
					boxes[b] = box
					queue.append(b)
		for a in queue:
			boxes[a] = box
	for i in roots:
		roots[i] = boxes[roots[i]]
	return roots


func _behind(a: Vector3, b: Vector3, c: Vector3, seam: float) -> bool:
	var slope: float = SEAMS[model].x
	return a.z + slope*a.y > seam and b.z + slope*b.y > seam and c.z + slope*c.y > seam


# Some exports join the bow to the fixed windshield or the sill to the
# fuselage. Only split those islands; take isolated arches and rails whole.
func _frame(bounds: AABB, body: bool, a: Vector3, b: Vector3, c: Vector3) -> bool:
	var p := (a + b + c) / 3
	var lo := bounds.position
	var hi := bounds.end
	var span := bounds.size
	match model:
		"Barak":
			# The painted arch and the inner gasket share the same bounds.
			return lo.z > -5.21 and hi.z < -2.63 and span.z > 2.55 and hi.y > 1.02
		"Falcon":
			if body:
				return lo.z > -3.1 and hi.z < -1.88 and hi.y > 1.02 and span.x > .6
			return span.z > 3 and hi.y > 1.03 and lo.y > .35
		"Hornet":
			if body:
				return hi.y > 1.55 and lo.y > .94 and _behind(a, b, c, -4.395)
			return lo.y > 1 and span.z > 2.8 and lo.z > -4.81
		"Eagle":
			return lo.z > -5.54 and hi.z < -2.16 and span.z > 3.2 and hi.y > 1.7
		"Strike":
			return span.z > 3.25 and hi.y > 2 and lo.y > 1.07 and p.z + .27*p.y > -5.16
		"Tomcat":
			if body:
				# Ejection seats share the body material, not the long outer skin.
				return (span.z > 3.5 and p.y > .805 + .067 * (p.z + 5.6)
					and p.z + .36*p.y > -5.20 and p.z < -1.93)
			var mirrors := lo.y > 1.1 and lo.z > -5.63 and hi.z < -5.47
			var rear_mirror := lo.y > 1.55 and lo.z > -4.10 and hi.z < -3.97
			return (span.z > 3.6 and hi.y > 1.64) or mirrors or rear_mirror
		"Fulcrum":
			# The arch shares the fixed windshield's forward edge. Lift its
			# aft half, both sill strips and the three mirrors, not the HUD.
			var mirror := lo.z > -3.85 and hi.z < -3.64 and lo.y > .85
			return mirror or (span.z > 1 and hi.y > 1.1 and _behind(a, b, c, -3.617)
				and p.z < -2.35 and p.y > .768 + .056 * (p.z + 3.72))
		"Flanker":
			if body:
				return lo.z > -6.1 and hi.z < -4.32 and lo.y > 1.67
			var rails := lo.y > 1.69 and span.z > 1 and lo.z > -6.06
			return rails or (span.z > 2.9 and hi.y > 2.24 and _behind(a, b, c, -5.38)
				and p.y > 1.65 + .12*(p.z+6.1))
		"Bundled":
			var bow := lo.z > -3.02 and hi.z < -2.89 and hi.y > 1.04
			var rail := (lo.z > -5.16 and hi.z < -1.58 and span.y < .18 and span.x < .22
				and lo.y > .32 and span.z > .13 and span.z < .7)
			return bow or rail
	return false
