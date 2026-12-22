extends RefCounted
## Streets, parked cars and two monuments, batched in 1 km cells.

const Coast := preload("res://scenery/waterfront/coast.gd")
const LIMITS := {"Street": 2400, "Parked": 1400}
const GRID := -0.158
var _batches := {}


class Batch:
	var poses: Array[Transform3D] = []
	var colors := PackedColorArray()


func _add(kind: String, p: Vector2, y: float, angle: float, scale := Vector3.ONE,
		color := Color.WHITE) -> void:
	var cell := Vector2i((p / 1000).floor())
	if not _batches.has(kind):
		_batches[kind] = {}
	if not _batches[kind].has(cell):
		_batches[kind][cell] = Batch.new()
	var batch: Batch = _batches[kind][cell]
	var basis := Basis(Vector3.UP, -angle).scaled_local(scale)
	batch.poses.append(Transform3D(basis, Vector3(p.x, y, p.y)))
	batch.colors.append(color)


func _near_cut(cuts: PackedFloat32Array, along: float) -> bool:
	for cut in cuts:
		if absf(along - cut) < 8.5:
			return true
	return false


func _streets(open_curbs := true) -> void:
	var junctions := {}
	if open_curbs:
		junctions = load("res://scenery/region/junctions.res").get_meta("cuts")
	var roads: PackedVector2Array = Coast.ROADS.get_meta("roads").duplicate()
	# Fill gaps in the traffic layer along the edges of Alamo Square.
	var avenue := Vector2(146.5, 0).rotated(GRID)
	var block := Vector2(0, 105).rotated(GRID)
	for i in range(-5, 1):
		var a := Vector2(4014, 5031) + i * block
		roads.append_array([a, a + block, Vector2.ZERO])
		if i in [-1, -3]:
			roads.append_array([a - 2*avenue, a, Vector2.ZERO, a, a + avenue, Vector2.ZERO])
		if i > -4 and i < -1:
			roads.append_array([a - 2*avenue, a - 2*avenue + block, Vector2.ZERO])
		if i == -2:
			roads.append_array([a, a + avenue, Vector2.ZERO])
	for i in range(0, roads.size(), 3):
		var a := roads[i]
		var b := roads[i+1]
		var axis := a.direction_to(b)
		var length := a.distance_to(b)
		var angle := axis.angle() - PI / 2
		# A strip has a lowered, unparked crossing at each end. Split only
		# the pavement at mapped junctions; the signal paths stay intact.
		var cuts: PackedFloat32Array = junctions.get((a+b)/2, PackedFloat32Array())
		var start := 0.0
		for j in cuts.size() + 1:
			var end := cuts[j] if j < cuts.size() else length
			var center := (a+b)/2 if cuts.is_empty() else a + axis * ((start+end)/2)
			_add("Street", center, 0, angle, Vector3(1, 1, end-start))
			start = end
		if length > 33:
			var curb := axis.orthogonal() * 6.8
			if not _near_cut(cuts, 12):
				_add("Corners", a + 12*axis + curb, 0, angle)
			if not _near_cut(cuts, length - 12):
				_add("Corners", b - 12*axis - curb, 0, angle + PI)
		for j in range(16, int(length)-15, 10):
			var seed_value := hash(a + axis*j)
			if seed_value % 3 == 0 or _near_cut(cuts, j):
				continue
			var side := 1 if seed_value % 2 == 0 else -1
			var p := a + j*axis + axis.orthogonal() * side * 4.8
			_add("Parked", p, 0, angle if side < 0 else angle + PI,
				Vector3.ONE, Coast.COLORS[(seed_value / 7) % Coast.COLORS.size()])


func install(bay: Node3D) -> void:
	_streets()
	var kit := preload("res://scenery/buildings/districts/kit.glb").instantiate()
	var finish := ShaderMaterial.new()
	finish.shader = preload("res://scenery/harbor/paint.gdshader")
	var street = bay.street
	street.shader = preload("res://scenery/buildings/districts/avenue.gdshader")
	street.drape(bay)
	street.set_shader_parameter("streets", bay.ground.get_shader_parameter("streets"))
	var strip := PlaneMesh.new()
	strip.size = Vector2(17, 1)
	strip.subdivide_width = 15
	strip.subdivide_depth = 31
	var distant := PlaneMesh.new()
	distant.size = strip.size
	distant.subdivide_width = 1
	distant.subdivide_depth = 9
	var car := preload("res://scenery/harbor/models.gd").new()
	for side in [-1, 1]:
		for z in [-1.57, 1.57]:
			car.box(side*0.89, 0.35, z, 0.26, 0.7, 0.74, Color(0.02,0.02,0.02))
			car.box(side*0.90, 0.35, z, 0.28, 0.39, 0.4, car.WHITE)
		car.box(side*0.85, 1.26, 0.32, 0.19, 0.67, 0.14, car.WHITE)
		car.box(side*1.03, 1.18, -1.02, 0.33, 0.14, 0.23, car.STEEL)
	var meshes := {"Street": strip, "Parked": car.car()}
	bay.furniture.cells = _batches["Corners"]
	_batches.erase("Corners")
	bay.furniture.name = "StreetFurniture"
	bay.add_child(bay.furniture)
	for kind in _batches:
		for batch: Batch in _batches[kind].values():
			var node: MultiMeshInstance3D = bay._scatter(meshes[kind], batch.poses, batch.colors, LIMITS[kind])
			node.set_meta("district", kind)
			if kind == "Street":
				var far: MultiMeshInstance3D = bay._scatter(distant, batch.poses, batch.colors, 5400)
				far.set_meta("district", "StreetFar")
				far.visibility_range_begin = LIMITS.Street
				bay.register_scenery(far)
				far.material_override = street
				far.extra_cull_margin = 320
				far.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			node.material_override = street
			node.extra_cull_margin = 320
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for name in ["CoitTower", "CityHall"]:
		var model: MeshInstance3D = kit.get_node(name)
		var p := Vector2(6372,1948) if name == "CoitTower" else Vector2(5190,4521)
		var y: float = bay.height_at(p.x, p.y)
		model.owner = null
		model.reparent(bay, false)
		model.position = Vector3(p.x, y, p.y)
		model.rotation.y = -GRID
		model.material_override = finish
		model.visibility_range_end = 9500
		bay.register_scenery(model)
		var prisms := []
		var levels := [[8.0,4,64]] if name == "CoitTower" else [[25,24,57],[19,57,76],[7,76,96]]
		for level in levels:
			var circle := PackedVector2Array()
			for i in 16:
				circle.append(p + Vector2.from_angle(i * TAU / 16) * level[0])
			prisms.append([circle, y + level[1], y + level[2]])
		model.set_meta("prisms", prisms)
	kit.free()
